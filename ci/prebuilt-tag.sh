#!/usr/bin/env bash
# Print the GitHub Release tag that holds the prebuilt package(s) of a packages/<dir>.
#   PKGBUILD folder -> pkg-<pkgname>-<pkgver>-<pkgrel>
#   AUR folder      -> pkg-<dir>-aur
set -euo pipefail
dir="${1%/}"
if [[ -f "$dir/PKGBUILD" ]]; then
    local_vars="$(grep -E "^(pkgname|pkgver|pkgrel)=" "$dir/PKGBUILD")"
    pkgname="" pkgver="" pkgrel=""
    eval "$local_vars"
    echo "pkg-${pkgname}-${pkgver}-${pkgrel}"
elif [[ -f "$dir/aur" ]]; then
    echo "pkg-$(basename "$dir")-aur"
else
    echo "no PKGBUILD or aur list in $dir" >&2
    exit 1
fi
