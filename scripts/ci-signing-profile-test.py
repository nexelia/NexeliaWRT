#!/usr/bin/env python3
"""Prove unrelated image CI can be unsigned while both AX50 profiles fail closed."""
import os,subprocess,tempfile
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
text=(repo/'include/image-commands.mk').read_text()
policy=text[text.index('# AX50\'s mandatory'):text.index('\nmetadata_gl_json')]
with tempfile.TemporaryDirectory() as d:
    root=Path(d);makefile=root/'Makefile'
    makefile.write_text(policy+'\nimage.bin:\n\t$(Build/append-metadata)\n')
    env={**os.environ,'PATH':str(repo/'staging_dir/host/bin')+':'+os.environ['PATH']}
    image=root/'image.bin'
    for options,ok in [([],True),(['CONFIG_TARGET_intel_mips_xrx500_DEVICE_tplink_archer-ax50-v1=y'],False),(['CONFIG_TARGET_lantiq_xrx500_DEVICE_tplink_archer-ax50-v1=y'],False)]:
        image.write_bytes(b'local firmware policy fixture')
        r=subprocess.run(['make','-s','-B','-f',str(makefile),*options,'image.bin'],cwd=root,env=env,capture_output=True)
        assert (r.returncode==0)==ok,(options,r.stderr)
        assert image.read_bytes()==b'local firmware policy fixture'
    print('PASS: generic unsigned image build succeeds; Intel/Lantiq AX50 refuse unsigned output')
