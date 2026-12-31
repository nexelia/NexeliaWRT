#!/usr/bin/env python3
"""Package the normal Lantiq kernel snapshot using OpenWrt's image pipeline.
Requires KDIR/vmlinux and vmlinux.debug from Kernel/CompileImage/Default,
not the vmlinux-initramfs variants. No rootfs construction or router access.
"""
import argparse,hashlib,json,os,subprocess,tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--build-tree',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--epoch',type=int,required=True);a=p.parse_args()
b=a.build_tree.resolve();dest=a.output_dir.resolve();assert not dest.exists();dest.mkdir(parents=True)
k=b/'build_dir/target-mips_interaptiv_musl/linux-lantiq_xrx500';linux=k/'linux-7.3.11';tools=b/'staging_dir/host/bin';cross=b/'staging_dir/toolchain-mips_interaptiv_gcc-15.3.0_musl/bin/mips-openwrt-linux-musl-'
env=os.environ.copy();env['STAGING_DIR']=str(b/'staging_dir/target-mips_interaptiv_musl');env['SOURCE_DATE_EPOCH']=str(a.epoch)
def run(cmd):subprocess.run(list(map(str,cmd)),check=True,env=env)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert (linux/'include/config/kernel.release').read_text().strip()=='7.3.11'
raw=dest/'kernel-code.bin'
run([str(cross)+'objcopy','-O','binary','-R','.reginfo','-R','.notes','-R','.note','-R','.comment','-R','.mdebug','-R','.note.gnu.build-id','-S',k/'vmlinux.debug',raw])
assert raw.read_bytes()==(k/'vmlinux').read_bytes(),'Normal kernel snapshot mismatch'
dts=b/'target/linux/lantiq/dts';source=dts/'grx500_tplink_archer-ax50-v1-slot-b.dts'
run([str(cross)+'cpp','-nostdinc','-x','assembler-with-cpp','-I'+str(dts),'-I'+str(dts/'include'),'-I'+str(linux/'include'),'-I'+str(linux/'scripts/dtc/include-prefixes'),'-undef','-D__DTS__',source,'-o',dest/'ax50.dts'])
run([linux/'scripts/dtc/dtc','-O','dtb','-i'+str(dts),'-o',dest/'ax50.dtb',dest/'ax50.dts'])
reference=k/'image-grx500_tplink_archer-ax50-v1-slot-b.dtb'
if reference.exists():assert (dest/'ax50.dtb').read_bytes()==reference.read_bytes(),'OpenWrt DTB differs'
(dest/'kernel.raw').write_bytes(raw.read_bytes()+(dest/'ax50.dtb').read_bytes())
run([tools/'lzma','e',dest/'kernel.raw','-lc1','-lp2','-pb2','-d18',dest/'kernel.lzma'])
run([tools/'mkimage','-A','mips','-O','linux','-T','kernel','-C','lzma','-a','0xa0020000','-e','0xa0020000','-n','MIPS OpenWrt Linux-7.3.11','-d',dest/'kernel.lzma',dest/'kernel.bin'])
assert (dest/'kernel.bin').stat().st_size<=25*126976
(dest/'provenance.json').write_text(json.dumps({'kernel_version':'7.3.11','epoch':a.epoch,'normal_elf_sha256':sha(k/'vmlinux.debug'),'normal_raw_sha256':sha(raw),'dtb_sha256':sha(dest/'ax50.dtb'),'kernel_sha256':sha(dest/'kernel.bin'),'kernel_bytes':(dest/'kernel.bin').stat().st_size,'initramfs':False},indent=2)+'\n')
