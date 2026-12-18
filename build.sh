#!/usr/bin/env bash
# Build the DrOS live ISO.
#
#   ./build.sh            on an Arch Linux machine (needs: archiso base-devel; uses sudo)
#   ./build.sh --docker   anywhere with Docker or Podman (runs an Arch container)
#
# Steps: build every package in packages/ into a local [dros] repo,
#        point the ISO profile at that repo, then run mkarchiso.
# The ISO lands in ./out/.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="${OUT:-$ROOT/out}"
WORK="${WORK:-$ROOT/work}"
REPO="$WORK/repo"
BUILDER="dros-builder"   # makepkg refuses to run as root, so root builds use this user

log() { printf '\033[38;2;123;92;255m==> DrOS:\033[0m %s\n' "$*"; }
die() { printf '\033[31mERROR:\033[0m %s\n' "$*" >&2; exit 1; }

as_root() { if (( EUID == 0 )); then "$@"; else sudo "$@"; fi; }

run_in_container() {
    # Docker first: mkarchiso needs real mounts, which rootless Podman can't do.
    # Override with CONTAINER_ENGINE=podman (run it with sudo for rootful Podman).
    local engine="${CONTAINER_ENGINE:-}"
    [[ -n "$engine" ]] || engine="$(command -v docker || command -v podman || true)"
    [[ -n "$engine" ]] || die "Neither docker nor podman is installed."
    log "Building inside an Arch Linux container with $(basename "$engine")"
    # --privileged: mkarchiso needs loop devices and mounts.
    "$engine" run --rm --privileged \
        -v "$ROOT":/dros \
        -e OUT=/dros/out -e WORK=/tmp/dros-work -e EXPORT_REPO \
        archlinux:latest \
        bash -c 'pacman -Syu --noconfirm --needed archiso base-devel git sudo && /dros/build.sh'
}

check_host() {
    [[ -f /etc/arch-release ]] || die "Not an Arch Linux host. Use: ./build.sh --docker"
    local tool
    for tool in mkarchiso makepkg repo-add; do
        command -v "$tool" >/dev/null || die "Missing $tool. Install with: sudo pacman -S --needed archiso base-devel"
    done
}

ensure_builder() {
    (( EUID == 0 )) || return 0
    id "$BUILDER" &>/dev/null || useradd -m "$BUILDER"
    # lets makepkg -s install build dependencies inside the container
    echo "$BUILDER ALL=(ALL) NOPASSWD: /usr/bin/pacman" > /etc/sudoers.d/90-dros-builder
    chmod 440 /etc/sudoers.d/90-dros-builder
}

# File name of the package a PKGBUILD produces (x86_64 or any).
prebuilt_name() {
    local pkgname pkgver pkgrel arch
    eval "$(grep -E '^(pkgname|pkgver|pkgrel)=' "$1")"
    arch="$(sed -nE "s/^arch=\('([a-z0-9_]+)'.*/\1/p" "$1")"
    echo "${pkgname}-${pkgver}-${pkgrel}-${arch:-x86_64}.pkg.tar.zst"
}

build_packages() {
    log "Building DrOS packages into $REPO"
    rm -rf "$WORK/pkgsrc" "$REPO"
    mkdir -p "$WORK/pkgsrc" "$REPO"

    local dir name built=0
    for dir in "$ROOT"/packages/*/; do
        name="$(basename "$dir")"
        [[ "$name" == _* ]] && continue                          # templates
        [[ -f "$dir/PKGBUILD" || -f "$dir/aur" ]] || continue
        if [[ -f "$dir/.wip" ]]; then log "  skip $name (has .wip)"; continue; fi

        # Heavy or AUR-only packages (.prebuilt) are built by .github/workflows/build-packages.yml
        # and downloaded into ./prebuilt before this runs.
        if [[ -f "$dir/.prebuilt" ]]; then
            local file aurpkg found
            if [[ -f "$dir/aur" ]]; then
                while read -r aurpkg; do
                    found="$(compgen -G "$ROOT/prebuilt/${aurpkg}-[0-9]*.pkg.tar.zst" | head -n1 || true)"
                    [[ -n "$found" ]] || die "Missing prebuilt AUR package '$aurpkg' in ./prebuilt (built by the 'Build prebuilt packages' workflow)."
                    log "  prebuilt $(basename "$found")"
                    cp "$found" "$REPO/"
                    built=$((built + 1))
                done < <(grep -vE '^\s*(#|$)' "$dir/aur")
                continue
            fi
            file="$(prebuilt_name "$dir/PKGBUILD")"
            if [[ -f "$ROOT/prebuilt/$file" ]]; then
                log "  prebuilt $name ($file)"
                cp "$ROOT/prebuilt/$file" "$REPO/"
                built=$((built + 1))
                continue
            fi
            log "  no prebuilt $file in ./prebuilt, building $name from source (slow)"
        fi

        # Packages that only ship files (.nodeps) can depend on other [dros] packages
        # that aren't installable on the build host yet, so skip makepkg's dependency check.
        local deps_flag="-s"
        [[ -f "$dir/.nodeps" ]] && deps_flag="-d"

        log "  makepkg $name"
        cp -R "$dir" "$WORK/pkgsrc/$name"
        if (( EUID == 0 )); then
            chown -R "$BUILDER" "$WORK/pkgsrc/$name"
            (cd "$WORK/pkgsrc/$name" && runuser -u "$BUILDER" -- makepkg "$deps_flag" -f --noconfirm)
        else
            (cd "$WORK/pkgsrc/$name" && makepkg "$deps_flag" -f --noconfirm)
        fi
        cp "$WORK/pkgsrc/$name"/*.pkg.tar.zst "$REPO/"
        built=$((built + 1))
    done
    (( built > 0 )) || die "No packages were built."
    repo-add -q "$REPO/dros.db.tar.gz" "$REPO"/*.pkg.tar.zst
    if [[ -n "${EXPORT_REPO:-}" ]]; then         # CI publishes these for installed systems
        mkdir -p "$OUT/repo"
        cp "$REPO"/*.pkg.tar.zst "$OUT/repo/"
    fi
}

prepare_profile() {
    log "Preparing ISO profile"
    rm -rf "$WORK/profile"
    cp -R "$ROOT/iso" "$WORK/profile"
    sed -i "s#@DROS_REPO_DIR@#$REPO#" "$WORK/profile/pacman.conf"
}

build_iso() {
    log "Running mkarchiso (this takes a while)"
    mkdir -p "$OUT"
    as_root rm -rf "$WORK/archiso"
    as_root mkarchiso -v -r -w "$WORK/archiso" -o "$OUT" "$WORK/profile"
    log "Done. ISO is in $OUT"
}

case "${1:-}" in
    --docker|--container) run_in_container ;;
    -h|--help) sed -n '2,10p' "$0" ;;
    "")
        check_host
        ensure_builder
        build_packages
        prepare_profile
        build_iso
        ;;
    *) die "Unknown option: $1 (try --help)" ;;
esac
