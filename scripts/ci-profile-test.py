#!/usr/bin/env python3
"""Check production-profile restrictions without requiring private build keys."""
import subprocess,tempfile
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
text=(repo/'package/base-files/Makefile').read_text()
guard=text[text.index('AX50_PROFILE:='):text.index('include $(INCLUDE_DIR)/kernel.mk')]
key=text[text.index('# AX50 firmware trust'):text.index('define Package/base-files/install\n')]
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'makefile';p.write_text(guard+key+'\nall:\n\t@echo "$(words $(Package/base-files/install-ax50-key))"\n')
    for target in ('intel_mips','lantiq'):
        profile='CONFIG_TARGET_'+target+'_xrx500_DEVICE_tplink_archer-ax50-v1=y'
        for args,ok,has_key in [([],True,False),(['CONFIG_PACKAGE_ead=y'],True,False),([profile,'CONFIG_PACKAGE_ead=m'],True,True),([profile,'CONFIG_PACKAGE_ead=y'],False,True)]:
            r=subprocess.run(['make','-s','-f',str(p),*args],capture_output=True)
            assert (r.returncode==0)==ok,(args,r.stderr)
            if ok:assert (int(r.stdout.strip())>0)==has_key,(args,r.stdout)
    print('PASS x86/Malta need no AX50 key; both AX50 profiles retain trust and service restrictions')
