#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Additional offline checks for the local AX50 v1 A candidate. Run from build root."""
import hashlib
import lzma
from pathlib import Path
import runpy
import struct
import subprocess as sp
import sys
import tarfile
import tempfile

def require(test, label):
    if not test:
        raise ValueError(label)
    print("OK", label)

def run(*args):
    return sp.check_output(args, text=True).strip()

def verify(path, work):
    verifier = runpy.run_path(str(Path(__file__).with_name("ax50-verify-image.py")))
    verifier['verify_upgrade'](path, '7.3.7', 'staging_dir/host/bin/fwtool')
    with tarfile.open(path, 'r:') as ar:
        kernel, root = [ar.extractfile('sysupgrade-tplink_archer-ax50-v1/'+k).read() for k in ('kernel','root')]
    raw = lzma.decompress(kernel[64:], format=lzma.FORMAT_ALONE)
    margin = 0x800000 + len(kernel) - 0x20000 - len(raw)
    print('kernel', len(kernel), 'unpacked',len(raw),'root',len(root),'margin',margin)
    require(margin >= 131072, 'U-Boot LZMA margin')
    extra = sum(max(0,(len(img)+126975)//126976 - count) for img,count in [(kernel,31),(root,119)])
    require(extra <= 246, 'UBI free space, extra LEBs '+str(extra))
    z, = Path('build_dir').glob('target-*/linux-intel-mips_xrx500/linux-7.3.7')
    cfg = (z/'.config').read_text().splitlines()
    for symbol in ['MTD_NAND_LANTIQ_XRX500','BCH','MTD_NAND_ECC_SW_BCH','MTD_UBI_BLOCK','UBIFS_FS','SQUASHFS','SQUASHFS_XZ','INTEL_GRX500_WDT']:
        require('CONFIG_'+symbol+'=y' in cfg, symbol)
    nm, = Path('staging_dir').glob('toolchain-*/bin/mips-openwrt-linux-musl-nm')
    symbols = {ln.split()[2]:int(ln.split()[0],16) for ln in run(nm,z.parent/'vmlinux.debug').splitlines() if len(ln.split())==3}
    require(symbols['_text']==0x80020000, 'linked text')
    start = symbols['__kernel_entry'] - symbols['_text']
    j, = struct.unpack_from('>I',raw,start)
    require(not any(raw[:start]) and j>>26==2 and (j & 0x3ffffff)*4==symbols['kernel_entry'] & 0xfffffff,'raw jump to kernel_entry')
    dt = work/'board.dtb'
    dt.write_bytes(raw[symbols['__appended_dtb']-symbols['_text']:])
    require(dt.read_bytes()==next(z.parent.glob('image-*ax50*.dtb')).read_bytes(),'matching appended DTB')
    def prop(node,key,kind='s'):
        return run('fdtget','-t',kind,dt,node,key)
    base='/nand-controller@16f00000'
    require(prop(base,'status')=='okay','NAND enabled')
    chip=base+'/nand@0'
    require(prop(chip,'nand-ecc-algo')=='bch' and prop(chip,'nand-ecc-strength','u')=='4' and prop(chip,'nand-ecc-step-size','u')=='512','BCH 4/512')
    offsets=[0,0x100000,0x140000,0x180000,0x1c0000,0x2c0000,0x7ec0000,0x8000000]
    for idx,name in enumerate(['uboot','ubootconfigA','ubootconfigB','gphyfirmware','calibration','system_sw','res']):
        offset=offsets[idx]
        node=chip+'/partitions/partition@%x'%offset
        require(prop(node,'label')==name and prop(node,'reg','u')==f'{offset} {offsets[idx+1]-offset}' and ('read-only' in run('fdtget','-p',dt,node).splitlines())==(idx!=5),name)
    squashfs=work/'root.squashfs'
    squashfs.write_bytes(root)
    dest=work/'tree'
    sp.run(['staging_dir/host/bin/unsquashfs4','-no-progress','-processors','2','-d',dest,squashfs,'etc','lib','usr','sbin','bin','www'],check=True,stdout=sp.DEVNULL)
    for name in ['lib/upgrade/platform.sh','usr/libexec/ax50-image-check','lib/preinit/15_extract_wifi_caldata.sh','etc/board.d/02_network','usr/libexec/ax50-factory-mac']:
        require((dest/name).read_bytes()==(Path('target/linux/intel-mips/xrx500/base-files')/name).read_bytes(),name)
    for name in ['lib/modules/7.3.7/wave600_wifi.ko','usr/sbin/relayd','etc/init.d/ax50-dc','usr/libexec/ax50-dc-up','usr/libexec/ax50-reconnect','usr/libexec/ax50-client-mode','usr/sbin/uhttpd']:
        require((dest/name).is_file(),name)
    require(any(b'directconnect=1' in f.read_bytes() for f in (dest/'etc/modules.d').glob('*') if f.is_file()),'DirectConnect')
    require(not any(dest.rglob('cal_wlan*.bin')) and not any((dest/n).exists() for n in ('etc/uci-defaults/98-ax50-ram','etc/init.d/ax50-ram-return','etc/dropbear/authorized_keys','etc/config/wireless')),'no lab defaults, calibration or authorized keys')
    print('SHA256',hashlib.sha256(path.read_bytes()).hexdigest())

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        verify(Path(sys.argv[1]),Path(work))
