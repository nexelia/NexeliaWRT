#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Validate a locally built AX50 uImage or sysupgrade before hardware tests."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import struct
import subprocess
import tarfile
import zlib

BOARD = "tplink,archer-ax50-v1"
LIMIT = 80 * 1024 * 1024


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify_kernel(image, version, ram):
    check(64 < len(image) <= LIMIT, "invalid image length")
    header = bytearray(image[:64])
    magic, crc, _, size, load, entry, payload_crc, os_id, arch, kind, comp, _ = (
        struct.unpack(">7I4B32s", header)
    )
    header[4:8] = bytes(4)
    check(magic == 0x27051956 and zlib.crc32(header) == crc, "bad uImage header")
    check(load == entry == 0xA0020000, "unexpected AX50 load or entry address")
    check((os_id, arch, kind) == (5, 5, 2), "expected Linux/MIPS kernel")
    payload = image[64:]
    check(len(payload) == size and zlib.crc32(payload) == payload_crc, "bad payload")
    check(not ram or comp == 0, "RAM boot requires an uncompressed uImage")
    if comp == 3:
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE, memlimit=LIMIT)
        raw = decoder.decompress(payload, max_length=LIMIT)
        check(decoder.eof and not decoder.unused_data, "incomplete or oversized LZMA stream")
    else:
        check(ram and comp == 0, "unexpected compression")
        raw = payload
    check(BOARD.encode() + b"\0" in raw, "missing AX50 board identifier")
    check(("Linux version " + version + " ").encode() in raw, "wrong kernel version")
    if ram:
        for marker in (b"070701", b"INITRAMFS=1", b"sbin/netifd", b"etc/inittab"):
            check(marker in raw, "missing uncompressed initramfs marker " + repr(marker))
    else:
        check(len(image) <= 8 * 1024 * 1024, "kernel exceeds bank A limit")
        margin = 0x800000 + len(image) - 0x20000 - len(raw)
        check(margin >= 128 * 1024, "insufficient LZMA expansion margin")
    return len(raw)


def verify_upgrade(path, version, fwtool):
    metadata = json.loads(subprocess.check_output([fwtool, "-i", "-", str(path)]))
    check(BOARD in metadata["supported_devices"], "missing supported device")
    check(metadata["version"]["target"] == "intel-mips/xrx500", "wrong OpenWrt target")
    prefix = "sysupgrade-tplink_archer-ax50-v1/"
    with tarfile.open(path, "r:") as archive:
        files = {}
        for member in archive:
            if member.isdir() and member.name.rstrip("/") == prefix.rstrip("/"):
                continue
            check(member.name.startswith(prefix) and member.isfile(), "unexpected member")
            name = member.name[len(prefix):]
            check(name not in files and name in ("CONTROL", "manifest.json", "kernel", "root"),
                  "unexpected or duplicate file")
            check(0 < member.size <= 64 * 1024 * 1024, "bad member length")
            files[name] = archive.extractfile(member).read()
    manifest = json.loads(files["manifest.json"])
    check(files["CONTROL"] == ("BOARD=" + BOARD + "\n").encode(), "wrong CONTROL")
    check(manifest["format"] == "ax50-a-v1" and manifest["board"] == BOARD, "wrong manifest")
    for name in ("kernel", "root"):
        check(len(files[name]) == manifest[name]["size"], "size mismatch " + name)
        check(hashlib.sha256(files[name]).hexdigest() == manifest[name]["sha256"],
              "hash mismatch " + name)
    root = files["root"]
    check(root[:4] == b"hsqs" and 96 <= struct.unpack_from("<Q", root, 40)[0] <= len(root),
          "invalid squashfs length")
    return verify_kernel(files["kernel"], version, False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("version")
    parser.add_argument("--fwtool", default="staging_dir/host/bin/fwtool")
    args = parser.parse_args()
    if args.image.name.endswith("-initramfs-kernel.bin"):
        length = verify_kernel(args.image.read_bytes(), args.version, True)
    elif args.image.name.endswith("-sysupgrade.bin"):
        length = verify_upgrade(args.image, args.version, args.fwtool)
    else:
        parser.error("unrecognized image type")
    print(f"{BOARD} Linux {args.version}, unpacked kernel {length} bytes")
