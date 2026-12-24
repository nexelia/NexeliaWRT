#!/usr/bin/env python3
"""Prepare an authenticated A/B channel from a signed NexeliaWRT image.

Does not contact a server or write router flash. Signing keys remain local.
"""
import argparse,hashlib,json,os,subprocess as sp,tarfile,tempfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for name in ('image','tools','keys','output'): p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--notes',type=Path)
a=p.parse_args(); tools=a.tools.resolve(); keys=a.keys.resolve()
env=dict(os.environ,PATH=str(tools)+os.pathsep+os.environ.get('PATH',''))
def run(*args,**kw): return sp.run([str(x) for x in args],check=True,env=env,**kw)
assert not a.output.exists()
assert sp.check_output([tools/'usign','-F','-p',keys/'key-build.pub'],text=True).strip()=='cccb68627c66a05a'
with tempfile.TemporaryDirectory() as d:
 t=Path(d)
 run(tools/'fwtool','-s',t/'cert',a.image)
 with (t/'unsigned').open('wb') as f: run(tools/'fwtool','-s','/dev/null','-T',a.image,stdout=f)
 run(tools/'ucert','-V','-m',t/'unsigned','-c',t/'cert','-p',keys/'key-build.pub')
 run(tools/'fwtool','-i',t/'meta',a.image)
 meta=json.loads((t/'meta').read_text()); v=meta['version']; version=v['version']
 import re
 assert re.fullmatch(r'20\d{2}\.\d{2}\.\d{2}-RTM\.\d{2}',version)
 assert v['dist']=='NexeliaWRT' and v['target']=='intel-mips/xrx500' and v['board']=='tplink_archer-ax50-v1'
 assert set(meta['supported_devices'])=={'tplink,archer-ax50-v1'}
 run('python3',Path(__file__).with_name('ax50-home-verify-rtm.py'),a.image)
 data=a.image.read_bytes(); size=len(data); digest=hashlib.sha256(data).hexdigest()
 assert 4194304<=size<=16777216
 line=f'NEXELIA-1 ax50-v1-eu intel-mips/xrx500 AB stable {version} {size} {digest}\n'.encode()
 (t/'body').write_bytes(line)
 run(tools/'usign','-S','-s',keys/'key-build','-m',t/'body','-x',t/'sig')
 run(tools/'usign','-V','-p',keys/'key-build.pub','-m',t/'body','-x',t/'sig')
 a.output.mkdir(mode=0o700,parents=True)
 (a.output/(digest+'.bin')).write_bytes(data)
 (a.output/'stable.txt').write_bytes(line+(t/'sig').read_bytes())
 if a.notes:
  notes=a.notes.read_text(encoding='utf-8')
  assert 0<len(notes.encode())<=14000 and '\x00' not in notes
  nf=a.output/(digest+'.notes')
  nf.write_text(f'{version} {digest}\n'+notes,encoding='utf-8')
  run(tools/'usign','-S','-s',keys/'key-build','-m',nf,'-x',str(nf)+'.sig')
  run(tools/'usign','-V','-p',keys/'key-build.pub','-m',nf,'-x',str(nf)+'.sig')
 (a.output/'firmware.pub').write_bytes((keys/'key-build.pub').read_bytes())
 print(line.decode().strip())
