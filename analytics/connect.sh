#!/bin/sh
set -eu
# Run on the Mac. The tunnel is available only on this Mac.
socket="$HOME/.ssh/slugs-matomo-tunnel"
host=chatgpt@granvillehouse.synology.me
if [ "${1:-}" = stop ]; then
  exec ssh -S "$socket" -O exit -p 2233 "$host"
fi
if ! ssh -S "$socket" -O check -p 2233 "$host" 2>/dev/null; then
  ssh -fNM -S "$socket" -o ExitOnForwardFailure=yes -o ServerAliveInterval=60 -L 127.0.0.1:19089:127.0.0.1:9089 -p 2233 "$host"
fi
curl -fsS --max-time 30 http://127.0.0.1:19089/ -o /dev/null
echo 'Open http://127.0.0.1:19089/ on this Mac'
