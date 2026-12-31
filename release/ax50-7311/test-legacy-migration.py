#!/usr/bin/env python3
"""Exercise legacy OTA compatibility without network or real flash writes.
Usage: ... OLD_SYSUPGRADE NEW_SYSUPGRADE
AX50_HOST_TOOLS points to built native fwtool/usign/unsquashfs tools.
Image signatures/ABI must also pass the composer; validation/sysupgrade here
are explicit stubs. This tests old-client protocol, metadata and bank routing.
"""
import hashlib,importlib.util,json,os,re,subprocess,sys,tarfile,tempfile,unittest
from pathlib import Path
repo=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('fixture',repo/'scripts/ax50-updater-test.py')
fixture=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixture)
old,new=map(Path,sys.argv[1:]);sys.argv=sys.argv[:1]
tools=Path(os.environ['AX50_HOST_TOOLS'])
with tempfile.TemporaryDirectory() as tmp:
 tmp=Path(tmp)
 with tarfile.open(old) as t:(tmp/'old.root').write_bytes(t.extractfile('sysupgrade-tplink_archer-ax50-v1/root').read())
 old_worker=subprocess.check_output([tools/'unsquashfs4','-cat',tmp/'old.root','usr/libexec/nexelia-update']).decode()
 old_version=subprocess.check_output([tools/'unsquashfs4','-cat',tmp/'old.root','etc/ax50-release']).decode()
 old_trust=re.search(r'^trust=(\S+)',old_worker,re.M)[1]
 missing_trust=subprocess.run([tools/'unsquashfs4','-cat',tmp/'old.root',old_trust.lstrip('/')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode!=0
 subprocess.run([tools/'fwtool','-i',tmp/'new.json',new],check=True)
 new_meta=json.loads((tmp/'new.json').read_text())
class Migration(unittest.TestCase):
 def worker(self,bank='A'):
  w=fixture.Worker();w.setUp();self.addCleanup(w.doCleanups)
  w.put('usr/libexec/nexelia-update',old_worker,0o755)
  if missing_trust:
   # Model the signed OWC.04 compatibility package, preserving its key.
   alias=w.r/old_trust.lstrip('/');real=alias.with_name('ecf211b8430a9f3c')
   alias.rename(real);alias.symlink_to(real.name)
  w.put('etc/ax50-release',old_version)
  w.put('proc/cmdline',f'active_bank={bank} root=/dev/ubiblock0_{1 if bank=="A" else 3}\n')
  w.image=new.read_bytes();w.sha=hashlib.sha256(w.image).hexdigest();w.version=new_meta['version']['version']
  body=f'NEXELIA-1 ax50-v1-eu {new_meta["version"]["target"]} AB stable {w.version} {len(w.image)} {w.sha}\n'
  w.put('web/body',body);w.sign('web/body','web/sig');w.put('web/stable.txt',body+(w.r/'web/sig').read_text())
  w.put('web/'+w.sha+'.bin',w.image);w.put('web/meta',json.dumps(new_meta))
  # Both legacy fetch variants are supported; no network leaves the namespace.
  w.mock('uclient-fetch','for last; do :; done; while [ "$1" != -O ]; do shift; done; cp "/web/${last##*/}" "$2"')
  return w
 def test_both_banks_download_and_stub_install(self):
  for bank in ('A','B'):
   with self.subTest(bank=bank):
    w=self.worker(bank)
    self.assertEqual(w.query('check')['state'],'available')
    self.assertEqual(w.query('download',w.sha)['state'],'ready')
    self.assertNotIn('write',w.actions())
    w.query('install',w.sha);self.assertEqual(w.actions().count('write'),1)
 def test_reject_other_target(self):
  w=self.worker();body=(w.r/'web/body').read_text();target=new_meta['version']['target']
  other='lantiq/xrx500' if target=='intel-mips/xrx500' else 'intel-mips/xrx500'
  w.put('web/body',body.replace(target,other));w.sign('web/body','web/sig');w.put('web/stable.txt',(w.r/'web/body').read_text()+(w.r/'web/sig').read_text())
  self.assertEqual(w.query('check')['error'],'signature');self.assertEqual(w.actions(),[])
 def test_reject_mismatched_metadata(self):
  w=self.worker();self.assertEqual(w.query('check')['state'],'available')
  metadata=json.loads(json.dumps(new_meta));metadata['version']['target']='other/xrx500';w.put('web/meta',json.dumps(metadata))
  self.assertEqual(w.query('download',w.sha)['error'],'metadata');self.assertNotIn('write',w.actions())
 def test_reject_corrupt_download(self):
  w=self.worker();self.assertEqual(w.query('check')['state'],'available')
  data=bytearray(w.image);data[100]^=1;w.put('web/'+w.sha+'.bin',data)
  self.assertEqual(w.query('download',w.sha)['error'],'checksum');self.assertNotIn('write',w.actions())
 def test_original_missing_trust_stops_without_flash(self):
  if not missing_trust:self.skipTest('Original image has the expected trust path')
  w=self.worker();(w.r/old_trust.lstrip('/')).unlink()
  self.assertEqual(w.query('check')['error'],'device');self.assertEqual(w.actions(),[])
if __name__=='__main__':
 if missing_trust:print('Legacy image is missing its updater trust path; positive protocol tests require the signed compatibility package.',flush=True)
 unittest.main()
