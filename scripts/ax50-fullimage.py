#!/usr/bin/env python3
"""Package an AX50 A/B sysupgrade into the established network-flasher format.

Only kernel and rootfs are accepted. No device access, calibration, bootloader
or encryption/signature changes. Original component bytes remain unchanged.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import tarfile
import zlib

HEADER = struct.Struct('>7I4B32s')
LEB = 126976


def header(payload, name, kind, timestamp, compression=0):
    raw = HEADER.pack(0x27051956, 0, timestamp, len(payload), 0, 0,
                      zlib.crc32(payload), 5, 5, kind, compression,
                      name.encode('ascii').ljust(32, b'\0'))
    return raw[:4] + struct.pack('>I', zlib.crc32(raw)) + raw[8:]


def convert(source, output):
    with tarfile.open(source) as bundle:
        prefix = 'sysupgrade-tplink_archer-ax50-v1/'
        manifest = json.load(bundle.extractfile(prefix + 'manifest.json'))
        if manifest.get('format') != 'ax50-ab-v2' or manifest.get('board') != 'tplink,archer-ax50-v1':
            raise ValueError('Not an AX50 v1 A/B v2 image')
        parts = {n: bundle.extractfile(prefix + n).read() for n in ('root', 'kernel')}
    for name, raw in parts.items():
        record = manifest[name]
        if len(raw) != record['size'] or hashlib.sha256(raw).hexdigest() != record['sha256']:
            raise ValueError('Component manifest mismatch: ' + name)
        if len(raw) > (25 if name == 'kernel' else 119) * LEB:
            raise ValueError('Component exceeds smallest bank: ' + name)
    kernel = parts['kernel']
    h = HEADER.unpack(kernel[:64])
    clean_header = kernel[:4] + b'\0' * 4 + kernel[8:64]
    if (h[0] != 0x27051956 or h[9] != 2 or h[8] != 5
            or h[1] != zlib.crc32(clean_header)
            or len(kernel) != 64 + h[3]
            or h[6] != zlib.crc32(kernel[64:])):
        raise ValueError('Invalid MIPS kernel uImage')
    if parts['root'][:4] != b'hsqs':
        raise ValueError('Root is not SquashFS')
    root = header(parts['root'], 'LTQCPE RootFS', 7, h[2], 3) + parts['root']
    sections = b''.join(p + b'\0' * (-len(p) % 16) for p in (root, kernel))
    payload = struct.pack('>II', len(sections), 0) + sections
    result = header(payload, 'OpenWrt Fullimage', 4, h[2]) + payload
    output = Path(output)
    with output.open('xb') as f:
        f.write(result)
    return {'filename': output.name, 'size': len(result),
            'sha256': hashlib.sha256(result).hexdigest(),
            'source_sha256': hashlib.sha256(Path(source).read_bytes()).hexdigest(),
            'components': {n: {'size': len(p), 'sha256': hashlib.sha256(p).hexdigest()}
                           for n, p in parts.items()}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sysupgrade', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(convert(args.sysupgrade, args.output), indent=2))
