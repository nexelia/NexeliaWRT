#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# Complete HTTPS downloads with bounded retries, validator-bound resume and
# official OpenWrt endpoint fallback. Callers still verify GPG/SHA-256.
set -eu
[ "$#" = 2 ] || { echo 'Usage: ci-fetch.sh https-url destination' >&2; exit 2; }
url=$1
dest=$2
case "$url" in https://*) ;; *) echo 'HTTPS required' >&2; exit 2 ;; esac
alternate=$url
case "$url" in
 https://downloads.cdn.openwrt.org/*) alternate=https://downloads.openwrt.org/${url#https://downloads.cdn.openwrt.org/} ;;
 https://downloads.openwrt.org/*) alternate=https://downloads.cdn.openwrt.org/${url#https://downloads.openwrt.org/} ;;
 https://sources.cdn.openwrt.org/*) alternate=https://sources.openwrt.org/${url#https://sources.cdn.openwrt.org/} ;;
 https://sources.openwrt.org/*) alternate=https://sources.cdn.openwrt.org/${url#https://sources.openwrt.org/} ;;
esac
umask 077
work=$(mktemp -d "${dest}.fetch.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
part=$work/part
headers=$work/headers
validator=''
attempt=1
deadline=$(( $(date +%s) + 2700 ))
while [ "$attempt" -le 32 ]; do
    remaining=$((deadline - $(date +%s)))
    [ "$remaining" -gt 0 ] || break
    timeout=300
    [ "$remaining" -ge "$timeout" ] || timeout=$remaining
    endpoint=$url
    [ "$attempt" -le 2 ] || endpoint=$alternate
    set -- --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --connect-timeout 20 --max-time "$timeout" --max-filesize 2147483648 \
        --speed-limit 1024 --speed-time 60 \
        --retry 0 --dump-header "$headers" --output "$part"
    if [ -s "$part" ] && [ -n "$validator" ]; then
        set -- "$@" --continue-at - --header "If-Range: $validator"
    else
        rm -f "$part"
    fi
    rc=0
    curl "$@" "$endpoint" || rc=$?
    if [ "$rc" = 0 ] && [ -s "$part" ]; then
        mv -f "$part" "$dest"
        exit 0
    fi
    # Keep a partial file only with a server validator. If the server ignores
    # the range (33) or rejects it (22), restart; never append a new resource.
    validator=$(awk '/^HTTP\// {tag=""; modified=""}
      tolower($1)=="etag:" {$1=""; sub(/^ /, ""); gsub(/\r/, ""); tag=$0}
      tolower($1)=="last-modified:" {$1=""; sub(/^ /, ""); gsub(/\r/, ""); modified=$0}
      END {if(tag!="" && tag !~ /^W\//) print tag; else print modified}' "$headers" 2>/dev/null || true)
    case "$rc" in 18|28|56) ;; *) rm -f "$part"; validator='' ;; esac
    retained=0
    [ ! -s "$part" ] || retained=$(wc -c <"$part")
    echo "Download interrupted (attempt $attempt/32, curl $rc, retained $retained bytes); retrying within 45-minute budget." >&2
    attempt=$((attempt + 1))
    [ "$attempt" -gt 32 ] || sleep 1
done
echo 'Download did not complete within bounded retries.' >&2
exit 1
