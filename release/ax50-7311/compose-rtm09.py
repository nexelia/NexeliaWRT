#!/usr/bin/env python3
"""Compose RTM.09 from verified RTM.08 userspace and a coherent 7.3.11 build.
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
a=parser.parse_args()
assert re.fullmatch(r'20\d\d\.\d\d\.\d\d-RTM\.09',a.version)
repo=Path(__file__).resolve().parents[2]
build=a.build_tree.resolve();keys=a.keys.resolve();tools=build/'staging_dir/host/bin'
base=a.base_image.resolve();dest=a.output_dir.resolve()
assert not dest.exists(),'Use a new output directory'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='e351f8df3dc2fe3c02218f80bfa23c1c233b1f2f17d914f5132c36b4fb56d31d','RTM.08 base mismatch'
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
 text=meta.read_text();assert '2026.12.24-RTM.08' in text and 'tplink,archer-ax50-v1' in text
 images=list((build/'bin/targets/intel-mips/xrx500').glob('*ax50-v1-squashfs-sysupgrade.bin'))
 assert len(images)==1,images
 verify(images[0],work,'new-build')
 prefix='sysupgrade-tplink_archer-ax50-v1'
 with tarfile.open(images[0]) as t:kernel=t.extractfile(prefix+'/kernel').read()
 assert b'7.3.11' in kernel[:64],'Unexpected kernel version in uImage name'
 assert len(kernel)<=25*126976,f'Kernel {len(kernel)} exceeds smaller-bank limit {25*126976}'
 (work/'kernel').write_bytes(kernel)
 with tarfile.open(base) as t:(work/'root.squashfs').write_bytes(t.extractfile(prefix+'/root').read())
 root=work/'root'
 run([tools/'unsquashfs4','-no-progress','-no-xattrs','-processors','4','-d',root,'-exclude-list','dev/console',';',work/'root.squashfs'])
 assert (root/'etc/ax50-release').read_text().strip()=='2026.12.24-RTM.08'
 assert not (root/'etc/config/network').exists() and not (root/'etc/config/wireless').exists()
 root_shadow=next(x for x in (root/'etc/shadow').read_text().splitlines() if x.startswith('root:'))
 assert root_shadow.split(':')[1]=='','Unexpected root password in base image'
 for p in (root/'etc/dropbear').glob('*host_key'):raise AssertionError('Private SSH host key in base')
 assert not (root/'root/.ssh/authorized_keys').exists()
 apk=[tools/'apk','--root',root,'--arch','mips_24kc','--no-network','--repositories-file','/dev/null','--keys-dir',root/'etc/apk/keys']
 installed=output([*apk,'info']).decode().splitlines()
 names=sorted(n for n in installed if n=='kernel' or n.startswith('kmod-'))
 assert len(names)==49 and 'kmod-wave600-wifi' in names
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
 assert len(relevant)==49 and all('-7.3.11' in x for x in relevant),relevant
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
 for name in ('etc/banner','etc/ax50-release','etc/openwrt_release','usr/lib/os-release'):
  p=root/name;p.write_text(p.read_text().replace('2026.12.24-RTM.08',a.version))
 assert next(x for x in (root/'etc/shadow').read_text().splitlines() if x.startswith('root:'))==root_shadow
 assert 'ax50-ab-v2' in (root/'usr/libexec/ax50-image-check').read_text()
 fs=work/'rootfs.squashfs'
 run([tools/'mksquashfs4',root,fs,'-nopad','-noappend','-root-owned','-comp','xz','-Xpreset','9','-Xe','-Xlc','0','-Xlp','2','-Xpb','2','-b','256k','-p','/dev/console c 600 0 0 5 1','-no-xattrs','-block-readers','4','-small-readers','4','-processors','4','-no-progress'])
 assert fs.stat().st_size<=119*126976,'Rootfs does not fit the smaller bank'
 name='NexeliaWRT-AX50-v1-EU-7.3.11-RTM.09'
 image=dest/(name+'-sysupgrade.bin')
 spec=importlib.util.spec_from_file_location('packer',repo/'scripts/ax50-pack-sysupgrade.py');packer=importlib.util.module_from_spec(spec);spec.loader.exec_module(packer)
 manifest=packer.build(work/'kernel',fs,image)
 meta.write_text(text.replace('2026.12.24-RTM.08',a.version))
 run([tools/'fwtool','-I',meta,image])
 shutil.copy2(keys/'key-build.ucert',work/'sign')
 run([tools/'usign','-S','-m',image,'-s',keys/'key-build','-x',work/'sig'])
 r=subprocess.run([str(tools/'ucert'),'-A','-c',str(work/'sign'),'-x',str(work/'sig')],env=env);assert r.returncode in (0,1)
 run([tools/'fwtool','-S',work/'sign',image]);verify(image,work,'final')
 with tarfile.open(image) as t:
  assert hashlib.sha256(t.extractfile(prefix+'/kernel').read()).hexdigest()==sha(work/'kernel')
  assert hashlib.sha256(t.extractfile(prefix+'/root').read()).hexdigest()==sha(fs)
 audit={'version':a.version,'kernel':'7.3.11','kernel_packages':relevant,'vermagic':list(vermagic),'manifest':manifest,'base_sha256':sha(base),'image_sha256':sha(image),'physical_boot_tested':False}
 (dest/'validation.json').write_text(json.dumps(audit,indent=2)+'\n')
 (dest/'SHA256SUMS').write_text(sha(image)+'  '+image.name+'\n')
 print('RTM.09 candidate composed and structurally verified. Physical AX50 boot remains untested.')
