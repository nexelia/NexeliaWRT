#!/usr/bin/env python3
"""Validate the OWC.04 repair guard and package in isolated temporary roots."""
import os,shutil,subprocess,sys,tarfile,tempfile
from pathlib import Path
repo=Path(__file__).resolve().parents[2];tools=Path(os.environ['AX50_HOST_TOOLS'])
old,package=map(Path,sys.argv[1:])
script=repo/'release/ax50-7311/owc04-ota-compat/pre-install'
with tempfile.TemporaryDirectory() as tmp:
 tmp=Path(tmp);root=tmp/'root'
 with tarfile.open(old) as t:(tmp/'root.squashfs').write_bytes(t.extractfile('sysupgrade-tplink_archer-ax50-v1/root').read())
 subprocess.run([tools/'unsquashfs4','-no-progress','-no-xattrs','-d',root,'-exclude-list','dev/console',';',tmp/'root.squashfs'],check=True,stdout=subprocess.DEVNULL)
 expected='ecf211b8430a9f3c';alias=root/'etc/ax50/keys/cccb68627c66a05a';key=root/'etc/ax50/keys'/expected
 assert key.is_file() and not alias.exists()
 subprocess.run([tools/'apk','--keys-dir',root/'etc/apk/keys','verify',package],check=True)
 guard=tmp/'guard';guard.mkdir();(guard/'tmp/sysinfo').mkdir(parents=True);(guard/'etc/ax50/keys').mkdir(parents=True)
 shutil.copy2(key,guard/'etc/ax50/keys'/expected);shutil.copy2(script,guard/'check')
 def query(version='2026.12.24-OWC.04',board='tplink,archer-ax50-v1',status=0):
  (guard/'etc/ax50-release').write_text(version+'\n');(guard/'tmp/sysinfo/board_name').write_text(board+'\n')
  cmd=['bwrap','--unshare-all','--uid','0','--gid','0','--die-with-parent','--clearenv','--bind',str(guard),'/', '--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--ro-bind',str(tools/'usign'),'/usign','--setenv','PATH','/:/usr/bin','--','/bin/sh','/check']
  result=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  assert (result.returncode==0)==(status==0),(result.returncode,result.stderr)
 query();query(version='2026.12.24-RTM.08',status=1);query(board='other,router',status=1)
 other=guard/'etc/ax50/keys/cccb68627c66a05a';other.write_text('unrelated key\n');query(status=1);other.unlink()
 other.symlink_to(expected);query();other.unlink()
 backup=(guard/'etc/ax50/keys'/expected).read_bytes();(guard/'etc/ax50/keys'/expected).write_text('invalid key\n');query(status=1)
 # Host APK exercises real signature/ownership/solver and payload installation.
 # Target shell scripts are separately tested above; host never executes MIPS.
 subprocess.run([tools/'fakeroot','--',tools/'apk','--root',root,'--arch','mips_interaptiv','--root-tmpfs=no','--no-network','--no-scripts','--no-logfile','--repositories-file','/dev/null','--keys-dir',root/'etc/apk/keys','add',package],check=True)
 assert alias.is_symlink() and alias.read_bytes()==key.read_bytes()
 print('PASS six guarded repair scenarios; legacy APK signature and actual alias installation; existing trust unchanged')
