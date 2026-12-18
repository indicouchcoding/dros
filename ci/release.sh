#!/usr/bin/env bash
# Publish a tagged DrOS release.
#   usage: ci/release.sh <iso path> <tag>
#
# With SourceForge set up (repo variables SOURCEFORGE_PROJECT and SOURCEFORGE_USER, secret
# SOURCEFORGE_SSH_KEY), the ISO goes to SourceForge, which has no 2 GB cap, and the GitHub
# Release holds the checksum, the signature and release.json for the website.
# Without it, the ISO is split into <2 GB parts on the GitHub Release, as before.
set -euo pipefail
iso_path=$1 tag=$2
cd "$(dirname "$iso_path")"
iso=$(basename "$iso_path")

[ -n "${DROS_SIGNING_KEY:-}" ] || { echo "::error::DROS_SIGNING_KEY is missing; refusing to publish an unsigned ISO"; exit 1; }
export GNUPGHOME=$(mktemp -d)
gpg --batch --quiet --import <<<"$DROS_SIGNING_KEY"
gpg --batch --yes --detach-sign "$iso"
[ -f "$iso.sha256" ] || sha256sum "$iso" > "$iso.sha256"
files=("$iso.sha256" "$iso.sig")

if [ -n "${SOURCEFORGE_PROJECT:-}" ] && [ -n "${SOURCEFORGE_USER:-}" ] && [ -n "${SOURCEFORGE_SSH_KEY:-}" ]; then
  key=$(mktemp); printf '%s\n' "$SOURCEFORGE_SSH_KEY" > "$key"; chmod 600 "$key"
  dest="/home/frs/project/$SOURCEFORGE_PROJECT/releases/$tag/"
  rsync -av --mkpath -e "ssh -i $key -o StrictHostKeyChecking=accept-new" \
    "$iso" "$iso.sha256" "$iso.sig" "$SOURCEFORGE_USER@frs.sourceforge.net:$dest"
  rm -f "$key"
  sf="https://sourceforge.net/projects/$SOURCEFORGE_PROJECT/files/releases/$tag"
  gh_dl="https://github.com/$GITHUB_REPOSITORY/releases/download/$tag"
  jq -n --arg version "${tag#v}" --arg date "$(date -u +%F)" --arg iso "$iso" \
        --argjson size "$(stat -c %s "$iso")" --arg sha "$(cut -d' ' -f1 "$iso.sha256")" \
        --arg dl "$sf/$iso/download" --arg shaurl "$gh_dl/$iso.sha256" --arg sigurl "$gh_dl/$iso.sig" \
        --arg all "https://sourceforge.net/projects/$SOURCEFORGE_PROJECT/files/releases/" \
    '{version:$version, date:$date, iso:$iso, size_bytes:$size, sha256:$sha,
      download:$dl, sha256_url:$shaurl, sig_url:$sigurl, all_releases:$all}' > release.json
  files+=(release.json)
  notes="Download DrOS from https://dros.indicouch.store/download/ (the ISO is hosted on SourceForge: $sf). Check it with $iso.sha256 and $iso.sig."
else
  echo "::warning::SourceForge isn't set up; splitting the ISO into parts on the GitHub Release instead"
  if [ "$(stat -c %s "$iso")" -gt 2000000000 ]; then
    split -b 1900M -d "$iso" "$iso.part"
    files+=("$iso".part*)
    notes="ISO is split into parts. Rejoin with: cat $iso.part* > $iso && sha256sum -c $iso.sha256"
  else
    files+=("$iso")
    notes="Verify with: sha256sum -c $iso.sha256"
  fi
fi

gh release create "$tag" "${files[@]}" -R "$GITHUB_REPOSITORY" --title "DrOS $tag" --notes "$notes"
