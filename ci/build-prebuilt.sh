#!/usr/bin/env bash
# Runs inside an archlinux container: build one packages/<dir> (a PKGBUILD, or a list of
# AUR packages) and copy the resulting packages to /dros/out-pkg.
set -euo pipefail
dir="/dros/packages/$1"
out=/dros/out-pkg
mkdir -p "$out"

pacman -Syu --noconfirm --needed base-devel git sudo
id builder &>/dev/null || useradd -m builder
echo "builder ALL=(ALL) NOPASSWD: /usr/bin/pacman" > /etc/sudoers.d/90-builder

build_dir() {  # build the PKGBUILD in $1 as the builder user; install it if $2 = install
    chown -R builder "$1"
    (cd "$1" && runuser -u builder -- env MAKEFLAGS="-j$(nproc)" makepkg -s --noconfirm ${2:+-i})
    cp "$1"/*.pkg.tar.zst "$out/"
}

if [[ -f "$dir/PKGBUILD" ]]; then
    cp -R "$dir" "/home/builder/$1"
    build_dir "/home/builder/$1"
else
    grep -vE '^\s*(#|$)' "$dir/aur" | while read -r name; do
        echo "==> AUR: $name"
        rm -rf "/home/builder/$name"
        git clone --depth 1 "https://aur.archlinux.org/$name.git" "/home/builder/$name"
        echo "==> $name: $(grep -E '^pkgver=' "/home/builder/$name/PKGBUILD")"
        build_dir "/home/builder/$name" install
    done
fi
ls -lh "$out"
