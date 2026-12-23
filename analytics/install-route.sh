#!/bin/sh
set -eu
cd "$(dirname "$0")"
dir=/usr/local/etc/nginx/conf.d/8997a0e6-62d3-4bd2-9eba-c23eae343cd1
target=$dir/user.conf.slugs-analytics
[ "$(id -u)" = 0 ] || exit 1
grep -Fq "include $dir/user.conf*" /etc/nginx/conf.d/.service.dfda0ed9-*
grep -Fq '"/volume1/web/slugs"' /etc/nginx/conf.d/.service.dfda0ed9-*
[ ! -e "$target" ] || { echo 'Route already exists. No changes made.'; exit 1; }
nginx -t
mkdir -p "$dir"
tmp=$(mktemp "$dir/.slugs.XXXXXX")
cat user.conf.slugs-analytics > "$tmp"
chmod 644 "$tmp"
ln "$tmp" "$target"
rm "$tmp"
if nginx -t && /usr/syno/bin/synosystemctl reload nginx; then
 echo 'SLUGS tracker route installed.'
else
 rm "$target"
 nginx -t && /usr/syno/bin/synosystemctl reload nginx
 exit 1
fi
