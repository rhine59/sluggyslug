#!/bin/sh
set -eu
cd "$(dirname "$0")"
test "$(id -u)" = 0
umask 077
mkdir -p secret
printf 'Enter your Google app password (input hidden): ' >&2
stty -echo
trap 'stty echo' EXIT HUP INT TERM
IFS= read -r password
stty echo
trap - EXIT HUP INT TERM
printf '\n' >&2
password=$(printf '%s' "$password" | tr -d ' ')
test "${#password}" = 16
temp=$(mktemp secret/.gmail.XXXXXX)
printf '%s\n' "$password" > "$temp"
unset password
chown 1026:100 "$temp"
mv "$temp" secret/gmail-app-password
[ -f /usr/local/etc/nginx/conf.d/8997a0e6-62d3-4bd2-9eba-c23eae343cd1/user.conf.slugs-digest ] || sh install-route.sh
