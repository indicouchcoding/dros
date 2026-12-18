#!/usr/bin/env bash
# Publish a tagged DrOS release.
#   usage: ci/release.sh <iso path> <tag>
#
# With Cloudflare R2 set up (secrets R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY), the ISO, its
# checksum and its signature go to the dros-downloads bucket, served at
# https://downloads.indicouch.store, and the GitHub Release holds the same small files plus
# release.json for the website. Without them, the ISO is split into <2 GB parts on the GitHub
# Release instead.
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

R2_ACCOUNT_ID=${R2_ACCOUNT_ID:-2d70ce64ab80d829ecc04748a15d9ea4}
R2_BUCKET=${R2_BUCKET:-dros-downloads}
DOWNLOADS=${DOWNLOADS_URL:-https://downloads.indicouch.store}
if [ -n "${R2_ACCESS_KEY_ID:-}" ] && [ -n "${R2_SECRET_ACCESS_KEY:-}" ]; then
  export AWS_ACCESS_KEY_ID=$R2_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY=$R2_SECRET_ACCESS_KEY
  export AWS_DEFAULT_REGION=auto
  # R2 doesn't take every checksum header newer AWS CLIs send by default
  export AWS_REQUEST_CHECKSUM_CALCULATION=when_required AWS_RESPONSE_CHECKSUM_VALIDATION=when_required
  s3="aws s3 --endpoint-url https://$R2_ACCOUNT_ID.r2.cloudflarestorage.com"
  dest="s3://$R2_BUCKET/releases/$tag"
  $s3 cp "$iso" "$dest/$iso" --content-type application/x-iso9660-image --content-disposition "attachment; filename=\"$iso\""
  $s3 cp "$iso.sha256" "$dest/$iso.sha256" --content-type text/plain
  $s3 cp "$iso.sig" "$dest/$iso.sig" --content-type application/pgp-signature
  base="$DOWNLOADS/releases/$tag"
  jq -n --arg version "${tag#v}" --arg date "$(date -u +%F)" --arg iso "$iso" \
        --argjson size "$(stat -c %s "$iso")" --arg sha "$(cut -d' ' -f1 "$iso.sha256")" \
        --arg dl "$base/$iso" --arg shaurl "$base/$iso.sha256" --arg sigurl "$base/$iso.sig" \
        --arg all "https://github.com/$GITHUB_REPOSITORY/releases" \
    '{version:$version, date:$date, iso:$iso, size_bytes:$size, sha256:$sha,
      download:$dl, sha256_url:$shaurl, sig_url:$sigurl, all_releases:$all}' > release.json
  files+=(release.json)
  notes="Download DrOS from https://dros.indicouch.store/download/ or directly: $base/$iso
Check it with $iso.sha256 and $iso.sig (signed with the DrOS key, fingerprint 343F 1789 3AE7 38B2 BD88 6E9A C9E0 773E FC4A EFB1)."
else
  echo "::warning::R2 isn't set up; splitting the ISO into parts on the GitHub Release instead"
  if [ "$(stat -c %s "$iso")" -gt 2000000000 ]; then
    split -b 1900M -d "$iso" "$iso.part"
    files+=("$iso".part*)
    notes="ISO is split into parts. Rejoin with: cat $iso.part* > $iso && sha256sum -c $iso.sha256"
  else
    files+=("$iso")
    notes="Verify with: sha256sum -c $iso.sha256"
  fi
fi

if gh release view "$tag" -R "$GITHUB_REPOSITORY" >/dev/null 2>&1; then
  # published on github.com first: add the files to it and fill in the notes
  gh release upload "$tag" "${files[@]}" -R "$GITHUB_REPOSITORY" --clobber
  gh release edit "$tag" -R "$GITHUB_REPOSITORY" --notes "$notes"
else
  gh release create "$tag" "${files[@]}" -R "$GITHUB_REPOSITORY" --title "DrOS $tag" --notes "$notes"
fi
