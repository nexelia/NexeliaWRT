#!/usr/bin/env python3
"""Compare pre/post-refresh patches on the exact quilt preimages (no build writes)."""
import argparse,concurrent.futures,json,subprocess,tempfile
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('linux_dir',type=Path)
parser.add_argument('--before',default='2144062770')
args=parser.parse_args()
repo=Path(__file__).resolve().parents[2]
def git(*a):return subprocess.check_output(['git',*a],cwd=repo)
paths=[p for p in git('diff','--name-only',args.before,'HEAD').decode().splitlines() if p.endswith('.patch')]
def file_pairs(text):
 pairs=[];old=None
 for line in text.splitlines():
  if line.startswith('--- '):old=line[4:].split()[0]
  elif line.startswith('+++ ') and old is not None:
   pairs.append((old,line[4:].split()[0]));old=None
 return pairs
def relative(name):
 if name=='/dev/null':return None
 p=Path(name.split('/',1)[1]);assert not p.is_absolute() and '..' not in p.parts
 return p
def check(name):
 old=git('show',args.before+':'+name).decode();new=(repo/name).read_text()
 group=('generic-backport' if '/backport-' in name else 'generic-hack' if '/hack-' in name else 'generic') if '/generic/' in name else 'platform'
 pc=args.linux_dir/'.pc'/group/Path(name).name
 pairs=file_pairs(old);assert pairs,name
 with tempfile.TemporaryDirectory(prefix='ax50-patch-refresh-') as tmp:
  a=Path(tmp)/'old';b=Path(tmp)/'new';a.mkdir();b.mkdir()
  affected=set()
  for before,after in pairs:
   src=relative(before);dst=relative(after)
   if src is not None:
    data=(pc/src).read_bytes()
    for root in (a,b):
     target=root/src;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    affected.add(src)
   if dst is not None:affected.add(dst)
  for root,patch,fuzz in ((a,old,2),(b,new,0)):
   p=subprocess.run(['patch','--batch','--fuzz='+str(fuzz),'-p1','-d',str(root)],input=patch.encode(),capture_output=True)
   if p.returncode:raise RuntimeError(name+': '+p.stdout.decode(errors='replace')[-1000:])
   if fuzz==0:assert b'offset ' not in p.stdout and b'with fuzz' not in p.stdout,name
  for path in affected:
   av=(a/path).read_bytes() if (a/path).exists() else None
   bv=(b/path).read_bytes() if (b/path).exists() else None
   if av!=bv:raise AssertionError(name+': different resulting bytes in '+str(path))
 return name
with concurrent.futures.ThreadPoolExecutor(4) as pool:
 results=list(pool.map(check,paths))
print(json.dumps({'patches':len(results),'result':'identical resulting source bytes','before':args.before}))
