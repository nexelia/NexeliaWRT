#!/usr/bin/env python3
"""Repack authenticated public source with launcher; never edit installer code."""
import argparse,gzip,hashlib,io,json,tarfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
expected='e531a5c01dca059608e2ba3ed15f114bc2d26d941a677fb29597a0f5c63ee64d'
assert hashlib.sha256(a.source.read_bytes()).hexdigest()==expected,'Original source SHA-256 mismatch'
base=Path(__file__).parent;prefix='NexeliaAX50-0.2.1-linux2';files={};modes={}
with tarfile.open(a.source) as old:
    for member in old:
        parts=Path(member.name).parts
        if len(parts)<2 or parts[1] not in ('installer','LICENSES'):continue
        assert '..' not in parts and not member.issym() and not member.islnk()
        if member.isfile():
            name='/'.join(parts[1:]);files[name]=old.extractfile(member).read();modes[name]=member.mode
original={name:hashlib.sha256(data).hexdigest() for name,data in files.items()}
for name in ('run-linux.sh','requirements-runtime.txt','README-LINUX.md'):
    files[name]=(base/name).read_bytes();modes[name]=0o755 if name.endswith('.sh') else 0o644
files['ORIGINAL-SOURCE.json']=(json.dumps({'source_sha256':expected,'unchanged_files':original},indent=2)+'\n').encode();modes['ORIGINAL-SOURCE.json']=0o644
a.output.parent.mkdir(parents=True,exist_ok=True)
assert not a.output.exists(),'Refusing to overwrite an existing artifact'
with a.output.open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as compressed,tarfile.open(fileobj=compressed,mode='w') as archive:
    for name in sorted(files):
        data=files[name];record=tarfile.TarInfo(prefix+'/'+name);record.size=len(data);record.mode=modes[name];record.mtime=0;record.uid=record.gid=0;record.uname=record.gname='root';archive.addfile(record,io.BytesIO(data))
print(hashlib.sha256(a.output.read_bytes()).hexdigest(),a.output.name)
