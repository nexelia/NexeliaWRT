#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# Emit only a complete mirror response to the existing hash-checking downloader.
set -eu
[ "$#" = 1 ] || exit 2
umask 077
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
"$(dirname "$0")/ci-fetch.sh" "$1" "$work/data"
cat "$work/data"
