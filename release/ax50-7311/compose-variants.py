#!/usr/bin/env python3
"""Compose the four AX50 profiles from signed production userspace and 7.3.11.
Host-only: does not contact or write to a router, nor publish an OTA channel.
"""
import argparse,hashlib,importlib.util,json,os,re,shutil,subprocess,tarfile,tempfile
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('--build-tree',type=Path,required=True)
parser.add_argument('--base-image',type=Path,required=True)
parser.add_argument('--keys',type=Path,required=True)
parser.add_argument('--output-dir',type=Path,required=True)
parser.add_argument('--version',required=True)
parser.add_argument('--target',choices=('intel-mips','lantiq'),required=True)
parser.add_argument('--flavour',choices=('nexeliawrt','owc'),required=True)
parser.add_argument('--kernel-file',type=Path,help='Locally built uImage; normal kernel, never initramfs')
a=parser.parse_args()
prefix_version='RTM.10' if a.flavour=='nexeliawrt' else 'OWC.06'
assert re.fullmatch(r'20\d\d\.\d\d\.\d\d-'+re.escape(prefix_version),a.version)
arch='mips_24kc' if a.target=='intel-mips' else 'mips_interaptiv'
dist='NexeliaWRT' if a.flavour=='nexeliawrt' else 'OpenWrt'
base_version='2026.12.24-RTM.08' if a.target=='intel-mips' else '2026.12.24-OWC.04'
base_hash={'intel-mips':'e351f8df3dc2fe3c02218f80bfa23c1c233b1f2f17d914f5132c36b4fb56d31d','lantiq':'14f621e5e92b8ba1613593ebbdb3ef755df0f0506f5243e3f275c70d5a8a747e'}[a.target]
repo=Path(__file__).resolve().parents[2]
build=a.build_tree.resolve();keys=a.keys.resolve();tools=build/'staging_dir/host/bin'
base=a.base_image.resolve();dest=a.output_dir.resolve()
assert not dest.exists(),'Use a new output directory'
assert hashlib.sha256(base.read_bytes()).hexdigest()==base_hash,'Production base mismatch'
assert os.geteuid()!=0 and not str(keys).startswith(str(repo)+'/')
dest.mkdir(mode=0o700,parents=True)
env=os.environ.copy();env['PATH']=str(tools)+':'+env.get('PATH','')
def run(cmd,**kw):return subprocess.run([str(x) for x in cmd],check=True,env=env,**kw)
def output(cmd):return subprocess.check_output([str(x) for x in cmd],env=env)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify(img,work,label):
 cert=work/(label+'.cert');unsigned=work/(label+'.unsigned')
 run([tools/'fwtool','-s',cert,img])
 with unsigned.open('wb') as f:run([tools/'fwtool','-s','/dev/null','-T',img],stdout=f)
 run([tools/'ucert','-V','-m',unsigned,'-c',cert,'-p',keys/'key-build.pub'])
with tempfile.TemporaryDirectory(prefix='.compose-',dir=dest) as tmp:
 work=Path(tmp);verify(base,work,'base')
 meta=work/'metadata.json';run([tools/'fwtool','-i',meta,base])
 text=meta.read_text();assert base_version in text and 'tplink,archer-ax50-v1' in text
 prefix='sysupgrade-tplink_archer-ax50-v1'
 if a.kernel_file:
  kernel=a.kernel_file.read_bytes()
 else:
  images=list((build/f'bin/targets/{a.target}/xrx500').glob('*ax50-v1-squashfs-sysupgrade.bin'))
  assert len(images)==1,images
  verify(images[0],work,'new-build')
  with tarfile.open(images[0]) as t:kernel=t.extractfile(prefix+'/kernel').read()
 assert b'7.3.11' in kernel[:64],'Unexpected kernel version in uImage name'
 assert len(kernel)<=25*126976,f'Kernel {len(kernel)} exceeds smaller-bank limit {25*126976}'
 (work/'kernel').write_bytes(kernel)
 with tarfile.open(base) as t:(work/'root.squashfs').write_bytes(t.extractfile(prefix+'/root').read())
 root=work/'root'
 run([tools/'unsquashfs4','-no-progress','-no-xattrs','-processors','4','-d',root,'-exclude-list','dev/console',';',work/'root.squashfs'])
 assert (root/'etc/ax50-release').read_text().strip()==base_version
 assert not (root/'etc/config/network').exists() and not (root/'etc/config/wireless').exists()
 root_shadow=next(x for x in (root/'etc/shadow').read_text().splitlines() if x.startswith('root:'))
 assert root_shadow.split(':')[1]=='','Unexpected root password in base image'
 for p in (root/'etc/dropbear').glob('*host_key'):raise AssertionError('Private SSH host key in base')
 assert not (root/'root/.ssh/authorized_keys').exists()
 apk=[tools/'apk','--root',root,'--arch',arch,'--no-network','--repositories-file','/dev/null','--keys-dir',root/'etc/apk/keys']
 installed=output([*apk,'info']).decode().splitlines()
 names=sorted(n for n in installed if n=='kernel' or n.startswith('kmod-'))
 assert len(names)>=25 and 'kmod-wave600-wifi' in names
 # The new module set uses the project's current APK signer. The old firmware
 # signer still signs the whole Lantiq migration image for existing devices.
 apk_keys=root/'etc/apk/keys'
 if not any(p.read_bytes()==(keys/'apk/public-key.pem').read_bytes() for p in apk_keys.glob('*.pem')):
  shutil.copy2(keys/'apk/public-key.pem',apk_keys/'nexelia-7311.pem')
 packages=[]
 for name in names:
  found=[p for p in (build/'bin').rglob(name+'-7.3.11*.apk') if p.name.startswith(name+'-7.3.11')]
  assert found and len({sha(p) for p in found})==1,('Missing or inconsistent new module',name)
  packages.append(found[0])
 run([tools/'apk','--keys-dir',root/'etc/apk/keys','verify',*packages])
 world=root/'etc/apk/world';world.write_text(re.sub(r'^kernel=[^\n]+$','kernel',world.read_text(),flags=re.M))
 run([tools/'fakeroot','--',*apk,'--no-scripts','--no-logfile','add',*packages])
 versions=output([*apk,'info','-v']).decode().splitlines()
 relevant=[x for x in versions if x.startswith('kernel-') or x.startswith('kmod-')]
 assert len(relevant)==len(names) and all('-7.3.11' in x for x in relevant),relevant
 module_root=root/'lib/modules'
 for p in module_root.iterdir():
  if p.is_dir() and not any(p.iterdir()):p.rmdir()
 assert sorted(p.name for p in module_root.iterdir() if p.is_dir())==['7.3.11']
 vermagic=set()
 for p in module_root.rglob('*.ko'):
  match=re.search(rb'\x00vermagic=([^\x00]+)',p.read_bytes());assert match,p
  assert match[1].startswith(b'7.3.11 '),p
  vermagic.add(match[1].decode())
 assert len(vermagic)==1,vermagic
 if a.target=='lantiq':
  reviewed,=list((build/'build_dir').glob('target-*/linux-lantiq_xrx500/linux-7.3.11/drivers/net/wireless/intel/wave600/wave600_wifi.ko'))
  run(['python3',repo/'scripts/ax50-calibration-security.py',reviewed,root/'lib/modules/7.3.11/wave600_wifi.ko'])
 # Build noarch UI packages from the common current source. Drivers stay
 # specific to the selected base; no binary packages cross architectures.
 def ui_package(name,version,license,depends,conffile=None):
  directory=work/name
  shutil.copytree(repo/f'package/nexelia/{name}/files',directory,symlinks=True)
  for p in directory.rglob('*'):
   if p.is_symlink():continue
   p.chmod(0o755 if p.is_dir() else 0o644)
  for p in directory.rglob('*'):
   if p.is_file() and (str(p.relative_to(directory)).startswith(('usr/libexec/','www/cgi-bin/','etc/uci-defaults/'))):p.chmod(0o755)
  records=directory/'lib/apk/packages';records.mkdir(parents=True,exist_ok=True)
  files=sorted('/'+str(p.relative_to(directory)) for p in directory.rglob('*') if (p.is_file() or p.is_symlink()) and not str(p.relative_to(directory)).startswith('lib/apk/'))
  (records/(name+'.list')).write_text('\n'.join(files)+'\n')
  if conffile:
   (records/(name+'.conffiles')).write_text(conffile+'\n')
   (records/(name+'.conffiles_static')).write_text(conffile+' '+sha(directory/conffile.lstrip('/'))+'\n')
   (directory/conffile.lstrip('/')).chmod(0o600)
  package=dest/(name+'-'+version+'.apk')
  run([tools/'fakeroot','--','sh','-ec','chown -R 0:0 "$1"; shift; exec "$@"','mkpkg',directory,tools/'apk','mkpkg','--info','name:'+name,'--info','version:'+version,'--info','arch:noarch','--info','license:'+license,'--info','description:AX50 community firmware interface','--info','depends:'+depends,'--files',directory,'--sign',keys/'apk/private-key.pem','--output',package])
  run([tools/'apk','--keys-dir',root/'etc/apk/keys','verify',package])
  run([tools/'fakeroot','--',*apk,'--no-scripts','--no-logfile','add',package])
  world.write_text(re.sub(r'^'+re.escape(name)+r'><[^\n]+$',name,world.read_text(),flags=re.M))
 ui_package('luci-app-ax50-home','1.0.0-r4','GPL-2.0-only','luci-base uhttpd uci iw','/etc/config/ax50_home')
 if a.flavour=='nexeliawrt':
  ui_package('luci-theme-nexelia','1.0.0-r4','Apache-2.0','luci-theme-bootstrap luci-base','/etc/config/nexelia_devices')
 elif 'luci-theme-nexelia' in output([*apk,'info']).decode().splitlines():
  run([tools/'fakeroot','--',*apk,'--no-scripts','--no-logfile','del','luci-theme-nexelia'])
 for component in ('luci-app-ax50-panel','luci-app-nexelia-update'):
  shutil.copytree(repo/f'package/nexelia/{component}/files',root,dirs_exist_ok=True,symlinks=True)
 update=root/'usr/libexec/nexelia-update'
 channel={('intel-mips','nexeliawrt'):'nexeliawrt',('lantiq','owc'):'openwrt',('intel-mips','owc'):'owc-intel-mips',('lantiq','nexeliawrt'):'nexeliawrt-lantiq'}[(a.target,a.flavour)]
 s=update.read_text().replace('/ax50-v1-eu/nexeliawrt', '/ax50-v1-eu/'+channel).replace('intel-mips/xrx500',a.target+'/xrx500')
 fingerprint=output([tools/'usign','-F','-p',keys/'key-build.pub']).decode().strip()
 assert re.fullmatch('[0-9a-f]{16}',fingerprint),fingerprint
 s=s.replace('trust=/etc/ax50/keys/cccb68627c66a05a','trust=/etc/ax50/keys/'+fingerprint)
 trust_path=root/'etc/ax50/keys'/fingerprint;trust_path.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(keys/'key-build.pub',trust_path)
 if a.flavour=='owc':s=s.replace('NexeliaWRT','OpenWrt').replace('-RTM\\.','-OWC\\.')
 update.write_text(s);update.chmod(0o755)
 for name in ('usr/libexec/rpcd/nexelia.update','etc/uci-defaults/91-nexelia-package-feeds'):(root/name).chmod(0o755)
 if a.flavour=='owc':
  p=root/'www/luci-static/resources/view/system/nexelia_update.js';p.write_text(p.read_text().replace('Nexelia WRT','OpenWrt Community'))
 media='/luci-static/nexelia' if a.flavour=='nexeliawrt' else '/luci-static/bootstrap'
 resources='/luci-static/nexelia-resources-r08c' if a.flavour=='nexeliawrt' else '/luci-static/resources'
 luci=root/'etc/config/luci';s=luci.read_text()
 for key,value in (('mediaurlbase',media),('resourcebase',resources)):
  s,n=re.subn(r"(option\s+"+key+r"\s+)'[^']*'",lambda m:m[1]+"'"+value+"'",s);assert n==1,(key,n)
 luci.write_text(s)
 # A kept /etc/config/luci must not point at resources from the other product.
 init=root/'etc/uci-defaults/92-ax50-release-profile'
 init.write_text('#!/bin/sh\nuci -q set luci.main.mediaurlbase='+"'"+media+"'\n"+'uci -q set luci.main.resourcebase='+"'"+resources+"'\nuci commit luci\nexit 0\n")
 init.chmod(0o755)
 for name in ('etc/banner','etc/ax50-release','etc/openwrt_release','usr/lib/os-release'):
  p=root/name;s=p.read_text().replace(base_version,a.version)
  if a.flavour=='owc':s=s.replace('NexeliaWRT','OpenWrt')
  elif a.target=='lantiq':s=s.replace('OpenWrt','NexeliaWRT')
  p.write_text(s)
 # No upstream target repository exists for either downstream AX50 port.
 feeds=root/'etc/apk/repositories.d/distfeeds.list'
 if feeds.exists():feeds.write_text(''.join(line for line in feeds.read_text().splitlines(True) if '/snapshots/targets/'+a.target+'/xrx500/' not in line))
 assert next(x for x in (root/'etc/shadow').read_text().splitlines() if x.startswith('root:'))==root_shadow
 assert 'ax50-ab-v2' in (root/'usr/libexec/ax50-image-check').read_text()
 run(['python3',repo/'scripts/ax50-image-security.py',root,'--apk',tools/'apk','--arch',arch])
 shutil.copy2(repo/'package/base-files/files/sbin/sysupgrade',root/'sbin/sysupgrade')
 (root/'sbin/sysupgrade').chmod(0o755)
 fs=work/'rootfs.squashfs'
 run([tools/'mksquashfs4',root,fs,'-nopad','-noappend','-root-owned','-comp','xz','-Xpreset','9','-Xe','-Xlc','0','-Xlp','2','-Xpb','2','-b','256k','-p','/dev/console c 600 0 0 5 1','-no-xattrs','-block-readers','4','-small-readers','4','-processors','4','-no-progress'])
 assert fs.stat().st_size<=119*126976,'Rootfs does not fit the smaller bank'
 name=dist+'-AX50-v1-EU-'+a.target+'-7.3.11-'+prefix_version
 image=dest/(name+'-sysupgrade.bin')
 spec=importlib.util.spec_from_file_location('packer',repo/'scripts/ax50-pack-sysupgrade.py');packer=importlib.util.module_from_spec(spec);spec.loader.exec_module(packer)
 manifest=packer.build(work/'kernel',fs,image)
 metadata=json.loads(text);metadata['version'].update(dist=dist,version=a.version,target=a.target+'/xrx500')
 meta.write_text(json.dumps(metadata)+'\n')
 run([tools/'fwtool','-I',meta,image])
 shutil.copy2(keys/'key-build.ucert',work/'sign')
 run([tools/'usign','-S','-m',image,'-s',keys/'key-build','-x',work/'sig'])
 r=subprocess.run([str(tools/'ucert'),'-A','-c',str(work/'sign'),'-x',str(work/'sig')],env=env);assert r.returncode in (0,1)
 run([tools/'fwtool','-S',work/'sign',image]);verify(image,work,'final')
 run(['python3',repo/'scripts/ax50-signature-security.py',image,root,'--tools',tools])
 with tarfile.open(image) as t:
  assert hashlib.sha256(t.extractfile(prefix+'/kernel').read()).hexdigest()==sha(work/'kernel')
  assert hashlib.sha256(t.extractfile(prefix+'/root').read()).hexdigest()==sha(fs)
 audit={'version':a.version,'target':a.target,'flavour':a.flavour,'architecture':arch,'channel':channel,'kernel':'7.3.11','kernel_packages':relevant,'vermagic':list(vermagic),'manifest':manifest,'base_sha256':sha(base),'image_sha256':sha(image),'physical_boot_tested':False}
 (dest/'validation.json').write_text(json.dumps(audit,indent=2)+'\n')
 (dest/'SHA256SUMS').write_text(sha(image)+'  '+image.name+'\n')
 print('AX50 candidate composed and structurally verified. Physical AX50 boot remains untested.')
