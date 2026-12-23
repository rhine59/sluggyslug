#!/bin/sh
set -eu
docker info --format 'Docker {{.ServerVersion}}'
docker compose version
df -h /volume1
for f in /var/log/nginx/*access* /var/log/httpd/*access* /var/packages/WebStation/var/log/*access*; do
  [ -f "$f" ] || continue
  ls -lh "$f"
done
if command -v nginx >/dev/null; then
  nginx -T 2>/dev/null | awk '/^[[:space:]]*server_name .*slugs[.]org[.]uk/ {print "SLUGS virtual host found"} /^[[:space:]]*access_log / {print "access_log", $2}' | sort -u
fi
