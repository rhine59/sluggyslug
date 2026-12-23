#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
if [ ! -e .env ]; then
  key=$(openssl rand -hex 32)
  (set -C; printf 'SLUGS_DB_PASSWORD=%s\n' "$key" > .env)
fi
docker compose -p slugs-analytics config -q
docker compose -p slugs-analytics up -d
