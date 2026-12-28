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
password=$(printf '%s' "$password" | /usr/bin/python3 -c 'import sys; print("".join(sys.stdin.read().split()))')
case "$password" in
  *[!a-z]*|'') printf 'Use the 16-letter Google app password.\n' >&2; exit 1 ;;
esac
if [ "${#password}" -ne 16 ]; then
  printf 'Use the 16-letter Google app password.\n' >&2
  exit 1
fi
temp=$(mktemp secret/.gmail.XXXXXX)
printf '%s\n' "$password" > "$temp"
unset password
chown 1026:100 "$temp"
mv "$temp" secret/gmail-app-password
[ -f /usr/local/etc/nginx/conf.d/8997a0e6-62d3-4bd2-9eba-c23eae343cd1/user.conf.slugs-digest ] || sh install-route.sh
