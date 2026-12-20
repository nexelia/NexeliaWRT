#!/bin/sh
# AX50 requires the expected SHA-256 from a separate authenticated channel.
set -eu
[ "$#" = 2 ] || { echo "Usage: $0 https-url trusted-sha256" >&2; exit 2; }
case "$1" in https://*) ;; *) exit 2 ;; esac
case "$2" in *[!0-9a-f]*) exit 2 ;; esac
[ "${#2}" = 64 ] || exit 2
name=${1##*/}
case "$name" in ''|.*|-*|*[!a-zA-Z0-9_.-]*) exit 2 ;; esac
dir=$(mktemp -d ./.ax50.XXXXXXXX) || exit 1
trap 'rm -rf "$dir"' EXIT
curl -fsSL --proto '=https' -o "$dir/data" "$1"
echo "$2  $dir/data" | sha256sum -c -
ln -T "$dir/data" "$name"
