#!/bin/bash
# Optional Debian amd64 host setup with an unpacked libncurses-dev.
# Run in a disposable build tree, after creating staging_dir/host or an
# interrupted first build, without changing system or target search paths.
set -euo pipefail
umask 022
prefix=$(realpath -- "${1:?unpacked Debian usr directory}")
libdir=$(realpath -- "${2:-/usr/lib/x86_64-linux-gnu}")
host=$PWD/staging_dir/host
test -f tools/util-linux/Makefile
test -f .config
for d in include lib; do
 test -d "$host/$d"
 test ! -L "$host/$d"
done
case "$(realpath "$host")" in "$PWD/staging_dir/host") ;; *) exit 2;; esac
declare -a links=()
for header in curses.h ncurses.h term.h ncurses_dll.h unctrl.h; do
 links+=("$prefix/include/$header" "$host/include/$header")
done
for lib in ncurses ncursesw tinfo; do
 links+=("$libdir/lib$lib.so.6" "$host/lib/lib$lib.so")
done
for ((i=0;i<${#links[@]};i+=2)); do
 from=${links[i]}; to=${links[i+1]}
 test -f "$from"
 if [[ -e "$to" || -L "$to" ]]; then
  [[ "$to" -ef "$from" ]] || { echo "Refusing to overwrite $to" >&2; exit 1; }
 fi
done
for ((i=0;i<${#links[@]};i+=2)); do
 [[ -e ${links[i+1]} ]] || ln -s -- "${links[i]}" "${links[i+1]}"
done
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
env -u CPATH -u LIBRARY_PATH cc -Werror -I"$host/include" -L"$host/lib" \
 -x c - -lncurses -ltinfo -o "$scratch/check" <<'C'
#include <stdio.h>
#include <ncurses.h>
#include <term.h>
int main(void) {
 int status;
 if (setupterm("dumb", 1, &status) != OK) return 1;
 (void)tigetnum("colors");
 return del_curterm(cur_term) != OK;
}
C
"$scratch/check"
echo "ncurses headers and runtime verified for host tools"
