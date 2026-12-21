#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# Read-only verification on the build host. No router operations.
set -eu
umask 077
test "$#" = 1 || { echo "usage: $0 AX50-...-sysupgrade.bin" >&2; exit 2; }
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
key=$here/firmware.pub
file=$(realpath -- "$1")
test -f "$file" && test "$(stat -c %s -- "$file")" = 10005314
for cmd in fwtool ucert usign; do command -v "$cmd" >/dev/null;done
test "$(usign -F -p "$key")" = cccb68627c66a05a
work=$(mktemp -d)
trap 'rm -f -- "$work/firmware" "$work/signature" "$work/payload"; rmdir -- "$work"' EXIT
cp -- "$file" "$work/firmware"
cd "$work"
echo '27f479c52c7afe6130eeea475f341d044f95d8611a199fc1cc643c03b53a916c  firmware' | sha256sum --strict -c -
fwtool -s signature firmware
fwtool -T -s /dev/null firmware >payload
ucert -V -m payload -c signature -p "$key"
echo 'PASS: signed NexeliaWRT Intel-MIPS 2026.12.19-rc5 for AX50 v1 EU, bank A'
