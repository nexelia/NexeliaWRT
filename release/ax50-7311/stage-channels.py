#!/usr/bin/env python3
"""Prepare and verify four legacy-compatible signed OTA trees, never deploy.
Each tree contains the image under its SHA-256 name, signed manifest and notes.
Keep the output private until a deliberate release-channel activation.
"""
import argparse,hashlib,json,os,re,shutil,subprocess,tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True);p.add_argument('--tools',type=Path,required=True);p.add_argument('--intel-keys',type=Path,required=True);p.add_argument('--lantiq-keys',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert not a.output.exists();a.output.mkdir(parents=True,mode=0o700)
channels={('intel-mips/xrx500','NexeliaWRT'):'nexeliawrt',('lantiq/xrx500','OpenWrt'):'openwrt',('intel-mips/xrx500','OpenWrt'):'owc-intel-mips',('lantiq/xrx500','NexeliaWRT'):'nexeliawrt-lantiq'};seen=set()
env=os.environ.copy();env['PATH']=str(a.tools.resolve())+os.pathsep+env.get('PATH','')
def run(cmd,**kwargs):return subprocess.run(list(map(str,cmd)),check=True,env=env,**kwargs)
for image in sorted(a.images.glob('*sysupgrade.bin')):
 with tempfile.TemporaryDirectory() as tmp:
  tmp=Path(tmp);run([a.tools/'fwtool','-i',tmp/'metadata',image]);metadata=json.loads((tmp/'metadata').read_text());v=metadata['version'];pair=(v['target'],v['dist']);channel=channels[pair]
  assert channel not in seen;seen.add(channel)
  assert metadata['supported_devices'] and set(metadata['supported_devices'])=={'tplink,archer-ax50-v1'}
  assert re.fullmatch(r'20\d\d\.\d\d\.\d\d-(RTM|OWC)\.\d\d',v['version'])
  keys=a.intel_keys if v['target']=='intel-mips/xrx500' else a.lantiq_keys
  run([a.tools/'fwtool','-s',tmp/'cert',image])
  with (tmp/'unsigned').open('wb') as f:run([a.tools/'fwtool','-s','/dev/null','-T',image],stdout=f)
  run([a.tools/'ucert','-V','-m',tmp/'unsigned','-c',tmp/'cert','-p',keys/'key-build.pub'])
  digest=hashlib.sha256(image.read_bytes()).hexdigest();size=image.stat().st_size
  assert 4194304<=size<=16777216
  out=a.output/'updates/ax50-v1-eu'/channel;out.mkdir(parents=True)
  body=f'NEXELIA-1 ax50-v1-eu {v["target"]} AB stable {v["version"]} {size} {digest}\n';(tmp/'body').write_text(body)
  run([a.tools/'usign','-S','-s',keys/'key-build','-m',tmp/'body','-x',tmp/'sig'])
  run([a.tools/'usign','-V','-p',keys/'key-build.pub','-m',tmp/'body','-x',tmp/'sig'])
  (out/'stable.txt').write_text(body+(tmp/'sig').read_text());assert len((out/'stable.txt').read_text().splitlines())==3
  shutil.copy2(image,out/(digest+'.bin'))
  note=out/(digest+'.notes');note.write_text(v['version']+' '+digest+'\nLinux 7.3.11; zgodny zestaw jądra i modułów; profil '+v['dist']+' / '+v['target']+'.\nKandydat do testów fizycznych.\n')
  run([a.tools/'usign','-S','-s',keys/'key-build','-m',note,'-x',out/(digest+'.notes.sig')])
assert seen==set(channels.values())
print('Verified four staged OTA channels; no server or stable channel was modified.')
