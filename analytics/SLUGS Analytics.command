#!/bin/bash
set -eu
host=granvillehouse.synology.me
ip=192.168.1.99
port=9449
url="https://$host:$port/"
curl -fsS --max-time 12 --resolve "$host:$port:$ip" "$url" -o /dev/null || {
  echo "Check that this Mac is connected to the Granville House LAN."
  exit 1
}
profile="$HOME/Library/Application Support/SLUGS Analytics"
mkdir -p -m 700 "$profile"
open -na "Google Chrome" --args --user-data-dir="$profile" --no-first-run --no-default-browser-check --host-resolver-rules="MAP $host:$port $ip:$port" "${url}index.php?module=CoreHome&action=index&idSite=1&period=day&date=today#?idSite=1&period=day&date=today&category=Dashboard_Dashboard&subcategory=2"
