#!/usr/bin/env bash
# Make the GitHub release of one version from the files in dist/.
#
#   scripts/release.sh v1.0.0               # check, then create the release with its assets
#   scripts/release.sh v1.0.0 --stage-only  # check and list, create nothing
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION="${1:?usage: release.sh <tag> [--stage-only]}"; shift
STAGE_ONLY=0
for arg in "$@"; do
  case "$arg" in
    --stage-only) STAGE_ONLY=1 ;;
    *) echo "unknown flag: $arg" >&2; exit 2 ;;
  esac
done

[ -f "docs/releases/$VERSION.md" ] || { echo "no release notes: docs/releases/$VERSION.md" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "the tree has changes that are not committed" >&2; exit 1; }
python3 scripts/check.py --fonts dist
python3 scripts/check-lines.py --fonts dist          # no line leaves 3 % of the QCF line; fetches the QCF fonts once
ASSETS=(dist/hafs-kfgqpc-{1405,1441}{,-thin,-extralight,-light,-bold}-{woff2,ttf}.zip dist/SHA256SUMS)
ls -l "${ASSETS[@]}"

[ "$STAGE_ONLY" = 1 ] && { echo "== staged only: nothing released"; exit 0; }

! gh release view "$VERSION" --repo quran-ws/quran-fonts >/dev/null 2>&1 || { echo "$VERSION is already released: cut a new one" >&2; exit 1; }

gh release create "$VERSION" "${ASSETS[@]}" --repo quran-ws/quran-fonts --title "$VERSION" \
  --notes-file "docs/releases/$VERSION.md"
