#!/usr/bin/env bash
# Publish the [dros] pacman repository as the GitHub Release "repo".
#   ci/publish-repo.sh out/repo
# Installed systems use:  Server = https://github.com/<owner>/<repo>/releases/download/repo
# DROS_SIGNING_KEY (an armored private GPG key without passphrase, an Actions secret) signs
# every package and the database; installed systems use "SigLevel = Required".
set -euo pipefail
dir="${1:?usage: publish-repo.sh <dir with *.pkg.tar.zst>}"
repo="${GITHUB_REPOSITORY:?}"
tag=repo

sudo chown -R "$(id -u):$(id -g)" "$dir"
docker run --rm -v "$PWD/$dir":/repo -e DROS_SIGNING_KEY archlinux:latest bash -euo pipefail -c '
    cd /repo
    rm -f dros.db* dros.files* ./*.sig
    sign=()
    if [ -n "${DROS_SIGNING_KEY:-}" ]; then
        echo "$DROS_SIGNING_KEY" | gpg --batch --import
        key=$(gpg --list-secret-keys --with-colons | awk -F: "/^fpr/ {print \$10; exit}")
        for p in ./*.pkg.tar.zst; do
            gpg --batch --yes --pinentry-mode loopback --passphrase "" -u "$key" --detach-sign "$p"
        done
        sign=(--sign --key "$key")
        echo "signed with $key"
    else
        echo "DROS_SIGNING_KEY is not set: installed DrOS systems require signed packages, refusing to publish" >&2
        exit 1
    fi
    repo-add "${sign[@]}" dros.db.tar.gz ./*.pkg.tar.zst
    # pacman asks for dros.db / dros.files; release assets cannot be symlinks
    for f in dros.db dros.files; do
        rm -f "$f" "$f.sig"    # repo-add leaves these as symlinks
        cp "$f.tar.gz" "$f"
        if [ -f "$f.tar.gz.sig" ]; then cp "$f.tar.gz.sig" "$f.sig"; fi
    done
    chown -R "$(stat -c %u:%g /repo)" /repo
'

if ! gh api "repos/$repo/releases/tags/$tag" >/dev/null 2>&1; then
    gh release create "$tag" --repo "$repo" --prerelease --latest=false \
        --title "DrOS package repository" \
        --notes "pacman repository for installed DrOS systems. Updated by every successful ISO build on main."
fi
gh release upload "$tag" "$dir"/* --repo "$repo" --clobber

# drop assets from older builds that are no longer in the repository
keep="$(cd "$dir" && ls -1)"
gh api "repos/$repo/releases/tags/$tag" -q '.assets[].name' | while read -r asset; do
    if ! grep -qxF "$asset" <<<"$keep"; then
        gh release delete-asset "$tag" "$asset" --repo "$repo" --yes
        echo "removed old $asset"
    fi
done
echo "published $(wc -l <<<"$keep") files to release '$tag'"
