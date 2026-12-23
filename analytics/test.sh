#!/bin/sh
set -eu
cd "$(dirname "$0")"
docker compose -p slugs-analytics config -q
address=$(docker compose -p slugs-analytics port analytics 80)
case "$address" in
  127.0.0.1:*) ;;
  *) echo "Unexpected listener: $address" >&2; exit 1;;
esac
docker compose -p slugs-analytics exec -T db healthcheck.sh --connect --innodb_initialized
curl -fsS --max-time 15 "http://$address/" -o /dev/null
echo "Database and private HTTP endpoint responded. Verify login and reporting separately."
