#!/bin/sh
# Validate exclusive creation of the failsafe handoff without running sysupgrade.
set -eu
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
handoff() { (umask 077; set -C; printf '%s\000%s\000%s' root image command >"$1"); }
handoff "$work/new"
[ "$(stat -c %a "$work/new")" = 600 ]
printf sentinel >"$work/victim"
ln -s "$work/victim" "$work/link"
if handoff "$work/link" 2>/dev/null; then exit 1; fi
[ "$(cat "$work/victim")" = sentinel ]
if handoff "$work/victim" 2>/dev/null; then exit 1; fi
[ "$(cat "$work/victim")" = sentinel ]
echo 'PASS exclusive handoff: private mode, existing file and symlink rejected'
