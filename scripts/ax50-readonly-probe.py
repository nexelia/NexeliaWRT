#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Produce a separate RAM uImage whose DT makes all AX50 MTD partitions read-only."""
from pathlib import Path
import struct
import subprocess as sp
import sys
import tempfile
import runpy
import zlib

verify=runpy.run_path(str(Path(__file__).with_name('ax50-verify-image.py')))['verify_kernel']
src,dst=map(Path,sys.argv[1:])
image=src.read_bytes()
verify(image,'7.3.7',True)
if b'ax50_ram_guard' not in image or b'AX50-PROBE' not in image:
    raise ValueError('Missing probe guard')
i=image.rfind(bytes.fromhex('d00dfeed'))
if i<64 or i+int.from_bytes(image[i+4:i+8],'big')!=len(image):
    raise ValueError('Unexpected DT size')
with tempfile.TemporaryDirectory() as work:
    dt=Path(work)/'probe.dtb'
    dt.write_bytes(image[i:])
    base='/nand-controller@16f00000/nand@0/partitions'
    nodes=sp.check_output(['fdtget','-l',dt,base],text=True).split()
    if len(nodes)!=7:
        raise ValueError('Unexpected NAND layout')
    for n in nodes:
        path=base+'/'+n
        sp.run(['fdtput',dt,path,'read-only'],check=True)
        if 'read-only' not in sp.check_output(['fdtget','-p',dt,path],text=True).split():
            raise ValueError(path)
    blob=dt.read_bytes()
p=image[64:i]+blob
header=bytearray(image[:64])
struct.pack_into('>I',header,4,0)
struct.pack_into('>I',header,12,len(p))
struct.pack_into('>I',header,24,zlib.crc32(p))
struct.pack_into('>I',header,4,zlib.crc32(header))
result=bytes(header)+p
verify(result,'7.3.7',True)
with dst.open('xb') as f:
    f.write(result)
print('Read-only probe',len(result),'CRC32 %08x'%zlib.crc32(result))
