#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare a refreshed kernel patch stack with its base and check idempotence."""
import argparse,os,re,shutil,subprocess as sp,tarfile
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
for name in ('repo','archive','host-tools','output','base-ref'):
 parser.add_argument('--'+name,required=True)
args=parser.parse_args()
repo=Path(args.repo).resolve();tools=Path(args.host_tools).resolve()
archive=Path(args.archive).resolve();qa=Path(args.output).resolve()
assert not qa.exists(), 'Use a new empty output directory'
qa.mkdir(parents=True)
source=qa/'linux-6.18.67'
if not source.exists():
 sp.run(['tar','-xJf',archive,'--no-same-owner','-C',qa],check=True)
for folder in [repo/'target/linux/generic/files',repo/'target/linux/generic/files-6.18',repo/'target/linux/lantiq/files',repo/'target/linux/lantiq/files-6.18']:
 if folder.exists():shutil.copytree(folder,source,dirs_exist_ok=True,symlinks=True)
patches=[]
for folder in ['generic/backport-6.18','generic/pending-6.18','generic/hack-6.18','lantiq/patches-6.18']:
 patches+=sorted((repo/'target/linux'/folder).glob('*.patch'))
paths=set()
for p in patches:
 for line in p.read_text().splitlines():
  if line.startswith(('--- a/','+++ b/')):
   rel=line.split()[1][2:];assert '..' not in Path(rel).parts;paths.add(rel)
env=dict(os.environ,PATH=str(tools)+':'+os.environ['PATH'],QUILT_DIFF_OPTS='-p')
for variant in ['original','refreshed']:
 d=qa/variant;d.mkdir(exist_ok=True);pd=d/'patches';pd.mkdir(exist_ok=True);series=[]
 for rel in paths:
  src=source/rel
  if src.is_file():dst=d/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
 for i,p in enumerate(patches):
  name=f'{i:04d}-{p.name}';series.append(name)
  payload=p.read_bytes() if variant=='refreshed' else sp.check_output(['git','show',args.base_ref+':'+str(p.relative_to(repo))],cwd=repo)
  (pd/name).write_bytes(payload)
 (pd/'series').write_text('\n'.join(series)+'\n')
 with (qa/(variant+'.log')).open('wb') as log:
  sp.run(['quilt','--quiltrc','/dev/null','push','-a'],cwd=d,env=env,stdout=log,stderr=sp.STDOUT,check=True)
 if variant=='refreshed':
  before={p.name:p.read_bytes() for p in pd.glob('*.patch')}
  # Refresh every applied patch in stack order, using the same options as CI.
  with (qa/'refresh.log').open('wb') as log:
   sp.run(['quilt','--quiltrc','/dev/null','pop','-a'],cwd=d,env=env,stdout=log,stderr=sp.STDOUT,check=True)
   for name in series:
    sp.run(['quilt','--quiltrc','/dev/null','push'],cwd=d,env=env,stdout=log,stderr=sp.STDOUT,check=True)
    sp.run(['quilt','--quiltrc','/dev/null','refresh','-p','ab','--no-index','--no-timestamps'],cwd=d,env=env,stdout=log,stderr=sp.STDOUT,check=True)
  assert all((pd/name).read_bytes()==raw for name,raw in before.items()),'Refresh must be idempotent'
for rel in paths:
 a=qa/'original'/rel;b=qa/'refreshed'/rel
 assert a.exists()==b.exists(),rel
 if a.is_file():assert a.read_bytes()==b.read_bytes(),rel
 # Populate the full kernel tree with exactly the validated result for Kconfig tests.
 if b.is_file():out=source/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(b,out)
 elif (source/rel).is_file():(source/rel).unlink()
print(f'PASS {len(patches)} patches: refresh idempotent and all {len(paths)} affected paths identical',flush=True)
