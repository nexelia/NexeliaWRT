#!/usr/bin/env python3
"""Validate the RTM.04 payload independently of the release signature tools."""
import hashlib,json,sys,tarfile
from pathlib import Path
with tarfile.open(sys.argv[1]) as t:
    prefix='sysupgrade-tplink_archer-ax50-v1/'
    m=json.load(t.extractfile(prefix+'manifest.json'))
    assert m['format']=='ax50-ab-v2' and m['board']=='tplink,archer-ax50-v1'
    for name in ('kernel','root'):
        raw=t.extractfile(prefix+name).read()
        assert len(raw)==m[name]['size'] and hashlib.sha256(raw).hexdigest()==m[name]['sha256']
        assert len(raw)<=(25 if name=='kernel' else 119)*126976
    assert t.extractfile(prefix+'kernel').read()[32:64].rstrip(b'\0')==b'MIPS NexeliaWRT RTM Linux-7.3.7'
print('PASS RTM kernel, A/B format, component checksums and bank limits')
