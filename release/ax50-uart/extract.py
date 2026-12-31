#!/usr/bin/env python3
"""Extract exact AX50 A/B-v2 UART components from an independently trusted OTA hash."""
import argparse,hashlib,io,json,re,tarfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('image',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
def check(ok,message):
    if not ok:raise SystemExit(message)
check(re.fullmatch('[0-9a-f]{64}',a.sha256),'Invalid trusted SHA-256')
check(a.image.stat().st_size<=64*1024*1024,'Image too large')
with a.image.open('rb') as source:data=source.read(64*1024*1024+1)
check(len(data)<=64*1024*1024,'Image too large')
check(hashlib.sha256(data).hexdigest()==a.sha256,'Image SHA-256 mismatch')
check(not a.output.exists(),'Output must be a new directory')
prefix='sysupgrade-tplink_archer-ax50-v1/'
with tarfile.open(fileobj=io.BytesIO(data)) as archive:
    members=[]
    for member in archive:
        members.append(member)
        check(len(members)<=5,'Unexpected archive layout')
    check(len(members)==5,'Unexpected archive layout')
    records={m.name: m for m in members};check(len(records)==len(members),'Duplicate archive paths')
    allowed={prefix.rstrip('/'),*(prefix+n for n in ('kernel','root','CONTROL','manifest.json'))}
    check(set(records)==allowed,'Unexpected archive paths')
    def read(name,limit):
        m=records[prefix+name];check(m.isfile() and m.size<=limit,'Unexpected member type/size')
        return archive.extractfile(m).read()
    manifest=json.loads(read('manifest.json',8192))
    check(manifest['format']=='ax50-ab-v2' and manifest['board']=='tplink,archer-ax50-v1','Wrong image format/model')
    parts={name:read(name,32*1024*1024) for name in ('kernel','root')}
    for name,value in parts.items():
        check(len(value)==manifest[name]['size'] and hashlib.sha256(value).hexdigest()==manifest[name]['sha256'],'Component mismatch')
a.output.mkdir(parents=True,mode=0o700)
for name,value in parts.items():(a.output/('kernel.bin' if name=='kernel' else 'rootfs.squashfs')).write_bytes(value)
(a.output/'manifest.json').write_text(json.dumps({'source_sha256':a.sha256,'image':manifest,'status':'components only; not a verified UART flashing procedure'},indent=2)+'\n')
print('Verified components extracted. No device was opened or written.')
