#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ssh -p 2233 chatgpt@granvillehouse.synology.me 'cd /volume1/docker/slugs-analytics && cat > pages.py && python3 pages.py --apply' < pages.py | ssh slugs-nas '
set -eu
d=$(mktemp -d)
trap '\''rm -rf "$d"'\'' EXIT
tar -xf - -C "$d"
test -s "$d/apply.sh"
cd /volume1/web/slugs/new
if test ! -e assets/slugs-traffic.js; then
  echo "/* Awaiting private verification of the public collector. */" > assets/slugs-traffic.js
  chmod 644 assets/slugs-traffic.js
fi
sh "$d/apply.sh" "$d"
'
