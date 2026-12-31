#!/usr/bin/env python3
"""Verify shipped signature policy against intact, unsigned and changed images."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
p=argparse.ArgumentParser();p.add_argument('image');p.add_argument('root');p.add_argument('--tools',required=True);a=p.parse_args()
image=Path(a.image).resolve();root=Path(a.root).resolve();tools=Path(a.tools).resolve()
env={**os.environ,'PATH':str(tools)+':'+os.environ['PATH']}
with tempfile.TemporaryDirectory(prefix='ax50-signature-') as name:
    work=Path(name)
    # Use the shipped shell policy with native builds of the same fwtool/ucert.
    policy=(root/'lib/upgrade/fwtool.sh').read_text().replace('/usr/bin/ucert',str(tools/'ucert')).replace('/etc/ax50/keys',str(root/'etc/ax50/keys'))
    script=work/'policy';script.write_text(policy+'\nverify_dir="$1"\nfwtool_check_signature "$2"\n')
    def check(file):
        return subprocess.run(['sh',script,work,file],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode
    assert check(image)==0, 'Valid signed image rejected'
    unsigned=work/'unsigned.bin'
    with unsigned.open('wb') as out:
        subprocess.run([tools/'fwtool','-q','-T','-s','/dev/null',image],stdout=out,check=True)
    assert check(unsigned)!=0, 'Unsigned firmware accepted'
    data=bytearray(image.read_bytes());data[1024]^=1
    changed=work/'changed.bin';changed.write_bytes(data)
    assert check(changed)!=0, 'Modified signed firmware accepted'
    print('PASS',image.name,'valid accepted; unsigned and modified rejected')
