#!/usr/bin/env bash
# Publish one release to cdn.quran.ws/fonts/quranws/.
#
#   scripts/publish-cdn.sh v1.0.0                  # download the release, stage, upload
#   scripts/publish-cdn.sh v1.0.0 --stage-only     # build the tree and the manifest, upload nothing
#   scripts/publish-cdn.sh v1.0.0 --from=dist      # take the zips from a folder instead of the release
#   scripts/publish-cdn.sh v1.0.0 --resume         # finish an upload that stopped before its manifest
#
#   fonts/quranws/v1.0.0/hafs-kfgqpc-1441/Normal/hafs-kfgqpc-1441-p001.woff2
#   fonts/quranws/v1.0.0/css/hafs-kfgqpc-1441.css
#   fonts/quranws/v1.0.0/index/hafs-kfgqpc-1441.json
#
# A version folder is written once and never rewritten. Fonts come from the release zips, each
# checked against SHA256SUMS. CSS, index and licence come from this checkout.
#
# Needs: curl (>= 7.75), unzip, sha256sum, jq, gh (unless --from). Credentials: see cdn-put.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
. scripts/cdn-put.sh

VERSION="${1:?usage: publish-cdn.sh <tag> [--stage-only] [--from=dir]}"; shift
STAGE_ONLY=0; FROM=; RESUME=0
for arg in "$@"; do
  case "$arg" in
    --stage-only) STAGE_ONLY=1 ;;
    --from=*) FROM="${arg#--from=}" ;;
    --resume) RESUME=1 ;;
    *) echo "unknown flag: $arg" >&2; exit 2 ;;
  esac
done

FAMILY=fonts/quranws
PREFIX="$FAMILY/$(cdn_version "$VERSION")"
STAGE="${STAGE_DIR:-dist/cdn}/$VERSION"
SRC="$STAGE/src"
rm -rf "$STAGE" && mkdir -p "$SRC"

if [ -z "$FROM" ]; then
  FROM="$STAGE/assets"
  gh release download "$VERSION" --repo quran-ws/quran-fonts -D "$FROM" -p '*.zip' -p SHA256SUMS
fi
# The whole set or nothing: two mushafs in five weights, every zip listed and whole.
for m in 1405 1441; do
  for w in Thin ExtraLight Light Normal Bold; do
    suffix=$([ $w = Normal ] && echo "" || echo "-${w,,}")
    zip="hafs-kfgqpc-$m$suffix-woff2.zip"
    [ -f "$FROM/$zip" ] || { echo "$zip is missing: an incomplete set is not published" >&2; exit 1; }
    grep -q "  $zip\$" "$FROM/SHA256SUMS" || { echo "$zip is not in SHA256SUMS" >&2; exit 1; }
  done
done
( cd "$FROM" && sha256sum -c SHA256SUMS >/dev/null ) || { echo "a zip fails its checksum" >&2; exit 1; }

for m in 1405 1441; do
  for w in Thin ExtraLight Light Normal Bold; do
    suffix=$([ $w = Normal ] && echo "" || echo "-${w,,}")
    zip="$FROM/hafs-kfgqpc-$m$suffix-woff2.zip"
    mkdir -p "$SRC/hafs-kfgqpc-$m/$w"
    unzip -q -j -o "$zip" '*.woff2' -d "$SRC/hafs-kfgqpc-$m/$w"
    got=$(find "$SRC/hafs-kfgqpc-$m/$w" -name '*.woff2' | wc -l | tr -d ' ')
    [ "$got" = 604 ] || { echo "$zip: $got fonts, not 604" >&2; exit 1; }
  done
done
cp -r css index "$SRC/"
cp LICENSE NOTICE.md "$SRC/"
fonts=$(find "$SRC" -name '*.woff2' | wc -l | tr -d ' ')
[ "$fonts" = 6040 ] || { echo "$fonts fonts, not 2 x 5 x 604" >&2; exit 1; }

( cd "$SRC" && find . -type f | sed 's|^\./||' | sort ) > "$STAGE/.files"
: > "$STAGE/.files.tsv"
while IFS= read -r f; do
  printf '%s\t%s\t%s\n' "$f" "$(wc -c < "$SRC/$f" | tr -d ' ')" "$(sha256 "$SRC/$f")" >> "$STAGE/.files.tsv"
done < "$STAGE/.files"
jq -n --arg version "$(cdn_version "$VERSION")" --arg base "https://$CDN_HOST/$PREFIX/" --rawfile tsv "$STAGE/.files.tsv" '
  {version: $version, base: $base, mushafs: ["hafs-kfgqpc-1405", "hafs-kfgqpc-1441"],
   files: ($tsv | rtrimstr("\n") | split("\n") | map(split("\t") | {name: .[0], bytes: (.[1]|tonumber), sha256: .[2]}))}
' > "$STAGE/manifest.json"
echo "== $(wc -l < "$STAGE/.files" | tr -d ' ') objects + manifest, $(du -sh "$SRC" | cut -f1)"

[ "$STAGE_ONLY" = 1 ] && { echo "== staged only: $STAGE"; exit 0; }

cdn_init
cdn_guard "$PREFIX" "$RESUME" || exit 1
export PREFIX SRC
xargs -P 16 -I{} bash -c 'cdn_put "$PREFIX/{}" "$SRC/{}"' < "$STAGE/.files"
cdn_put "$PREFIX/manifest.json" "$STAGE/manifest.json" "public, max-age=300"
cdn_latest "$FAMILY" "$(cdn_version "$VERSION")"
echo "== published https://$CDN_HOST/$PREFIX/manifest.json"
