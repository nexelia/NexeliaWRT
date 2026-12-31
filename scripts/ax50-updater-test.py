#!/usr/bin/env python3
"""Run the shipped updater in an isolated filesystem. Flashing is always a stub."""
import hashlib,json,os,subprocess as sp,tempfile,unittest
from pathlib import Path
FILES=Path(__file__).resolve().parents[1]/'package/nexelia/luci-app-nexelia-update/files'
TOOLS=Path(os.environ['AX50_HOST_TOOLS'])
class Worker(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.r=Path(self.tmp.name)
  for d in ('usr/sbin','usr/libexec','usr/share/libubox','sbin','tmp','proc','dev','etc/ssl/certs','var/run','web'):(self.r/d).mkdir(parents=True,exist_ok=True)
  self.put('usr/libexec/nexelia-update',(FILES/'usr/libexec/nexelia-update').read_text(),0o755)
  self.put('etc/ax50-release','2026.12.24-RTM.04\n'); self.put('tmp/sysinfo/board_name','tplink,archer-ax50-v1\n')
  self.put('proc/cmdline','active_bank=A root=/dev/ubiblock0_1\n');self.put('proc/meminfo','MemAvailable: 160000 kB\n')
  self.put('etc/ssl/certs/ca-certificates.crt','mock')
  for i,name in enumerate('kernelA rootfsA kernelB rootfsB data_vol rootfs_data'.split()):self.put(f'sys/class/ubi/ubi0_{i}/name',name+'\n')
  self.key=self.r/'key';pub=self.r/'etc/ax50/keys/cccb68627c66a05a';pub.parent.mkdir(parents=True)
  sp.run([TOOLS/'usign','-G','-s',self.key,'-p',pub],check=True)
  self.image=b'Q'*4194304;self.sha=hashlib.sha256(self.image).hexdigest();self.version='2026.12.24-RTM.05'
  body=f'NEXELIA-1 ax50-v1-eu intel-mips/xrx500 AB stable {self.version} {len(self.image)} {self.sha}\n'
  self.put('web/body',body);self.sign('web/body','web/sig');self.put('web/stable.txt',body+(self.r/'web/sig').read_text())
  self.put('web/'+self.sha+'.bin',self.image)
  self.put('web/'+self.sha+'.notes',f'{self.version} {self.sha}\nZmiany: "test"\nNowy panel.\n');self.sign('web/'+self.sha+'.notes','web/'+self.sha+'.notes.sig')
  self.put('web/meta',json.dumps({'version':dict(dist='NexeliaWRT',target='intel-mips/xrx500',board='tplink_archer-ax50-v1',version=self.version)}))
  self.mock('logger','exit 0')
  self.mock('awk','exec /usr/bin/mawk "$@"')
  self.mock('df','echo "tmpfs 65536 0 65536 0% /tmp"')
  self.mock('uclient-fetch','for last; do :; done; cp "/web/${last##*/}" "$7"')
  self.mock('fwtool','cp /web/meta "$3"')
  self.mock('jsonfilter','jq -r "$(echo "$4" | sed "s/^@//")" "$2"')
  self.mock('validate_firmware_image','echo \'{"valid":true,"allow_backup":true,"tests":{"fwtool_signature":true,"fwtool_device_match":true}}\'','usr/libexec')
  self.mock('sysupgrade','if [ "$1" = -T ]; then echo verify >>/var/actions; else echo write >>/var/actions; fi','sbin')
  # Native fixture for jshn's JSON construction; the actual MIPS jshn is checked separately.
  self.put('usr/share/libubox/jshn.sh', '''json_init() { J='{}'; }
json_add_string() { J=$(printf '%s' "$J" | jq -c --arg k "$1" --arg v "$2" '.+{($k):$v}'); }
json_add_int() { J=$(printf '%s' "$J" | jq -c --arg k "$1" --argjson v "$2" '.+{($k):$v}'); }
json_dump() { printf '%s\\n' "$J"; }
''')
 def put(self,name,data,mode=0o600):
  p=self.r/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data.encode() if isinstance(data,str) else data);p.chmod(mode)
 def mock(self,name,body,folder='usr/sbin'):self.put(folder+'/'+name,'#!/bin/sh\nset -eu\n'+body+'\n',0o755)
 def sign(self,src,dst):sp.run([TOOLS/'usign','-S','-s',self.key,'-m',self.r/src,'-x',self.r/dst],check=True)
 def query(self,*args):
  cmd=['bwrap','--unshare-all','--uid','0','--gid','0','--die-with-parent','--new-session','--clearenv','--bind',self.r,'/','--ro-bind','/usr/lib','/usr/lib','--ro-bind','/usr/lib64','/usr/lib64','--ro-bind','/usr/bin','/usr/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--ro-bind','/usr/bin','/bin','--ro-bind',TOOLS/'usign','/usr/sbin/usign','--dev','/dev','--','/bin/sh','-c','/usr/libexec/nexelia-update "$@"; if [ "$1" != status ]; then flock -w 25 /var/run/nexelia-update/lock /bin/true; /usr/libexec/nexelia-update status; fi','worker',*args]
  out=sp.check_output(cmd,timeout=30).decode().splitlines();return json.loads(out[-1])
 def actions(self):
  p=self.r/'var/actions';return p.read_text().splitlines() if p.exists() else []
 def test_download_only_and_notes(self):
  s=self.query('check');self.assertEqual(s['state'],'available');self.assertIn('"test"',s['changelog'])
  s=self.query('download',self.sha);self.assertEqual(s['state'],'ready');self.assertEqual(s['progress'],100);self.assertNotIn('write',self.actions())
 def test_transient_network_failure_retried(self):
  self.mock('uclient-fetch', 'if [ ! -f /var/retried ]; then touch /var/retried; exit 4; fi; for last; do :; done; cp "/web/${last##*/}" "$7"')
  self.assertEqual(self.query('check')['state'],'available')
 def test_persistent_network_failure_stops(self):
  self.mock('uclient-fetch','exit 4')
  self.assertEqual(self.query('check')['error'],'network');self.assertEqual(self.actions(),[])
 def test_combined(self):
  self.query('check');self.assertEqual(self.query('upgrade',self.sha)['state'],'installing');self.assertEqual(self.actions(),['verify','verify','write'])
 def test_corrupt_image_never_installs(self):
  self.query('check');self.put('web/'+self.sha+'.bin',b'X'*4194304)
  self.assertEqual(self.query('upgrade',self.sha)['error'],'checksum');self.assertEqual(self.actions(),[])
 def test_bad_notes_not_displayed(self):
  self.put('web/'+self.sha+'.notes','bad');s=self.query('check');self.assertEqual(s['state'],'available');self.assertEqual(s['changelog'],'')
 def test_notes_for_other_image_not_displayed(self):
  n='web/'+self.sha+'.notes';self.put(n,f'{self.version} '+('0'*64)+'\nWrong image\n');self.sign(n,n+'.sig');self.assertEqual(self.query('check')['changelog'],'')
 def test_bank_b(self):
  self.put('proc/cmdline','active_bank=B root=/dev/ubiblock0_3\n');self.query('check');self.assertEqual(self.query('upgrade',self.sha)['state'],'installing')
 def test_download_progress_and_interruption(self):
  import fcntl
  self.query('check');state=self.r/'var/run/nexelia-update'
  info=json.loads((state/'status').read_text());info['state']='downloading'
  (state/'status').write_text(json.dumps(info));(state/'part').write_bytes(b'Q'*2097152)
  with (state/'lock').open('rb') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   current=self.query('status');self.assertEqual(current['received'],2097152);self.assertEqual(current['progress'],50)
  self.assertEqual(self.query('status')['error'],'interrupted')
 def test_invalid_firmware_does_not_install(self):
  self.query('check');self.mock('sysupgrade','exit 1','sbin')
  self.assertEqual(self.query('upgrade',self.sha)['error'],'validation');self.assertEqual(self.actions(),[])
if __name__=='__main__':unittest.main()
