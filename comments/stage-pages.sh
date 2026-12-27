#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ssh -p 2233 chatgpt@granvillehouse.synology.me 'cd /volume1/docker/slugs-comments && cat > stage-pages.py && python3 stage-pages.py --apply' < stage-pages.py | ssh slugs-nas '
set -eu
d=$(mktemp -d)
trap '\''rm -rf "$d"'\'' EXIT
tar -xf - -C "$d"
test -s "$d/apply.sh"
cd /volume1/web/slugs/new
sh "$d/apply.sh" "$d"
'
