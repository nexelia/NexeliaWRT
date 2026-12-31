#!/usr/bin/env python3
"""Test candidate userspace with QEMU user mode and simulated hardware, no flash."""
import json,os,subprocess,sys,tarfile,tempfile
from pathlib import Path
repo=Path(__file__).resolve().parents[2];tools=Path(os.environ['AX50_HOST_TOOLS'])
for argument in sys.argv[1:]:
 image=Path(argument);audit=json.loads((image.parent/'validation.json').read_text())
 with tempfile.TemporaryDirectory() as tmp:
  qa=Path(tmp)
  with tarfile.open(image) as t:(qa/'root.squashfs').write_bytes(t.extractfile('sysupgrade-tplink_archer-ax50-v1/root').read())
  root=qa/'root'
  subprocess.run([tools/'unsquashfs4','-no-progress','-no-xattrs','-processors','4','-d',root,'-exclude-list','dev/console',';',qa/'root.squashfs'],check=True,stdout=subprocess.DEVNULL)
  subprocess.run(['python3',repo/'scripts/ax50-home-test.py',root],check=True)
  subprocess.run(['node',repo/'scripts/ax50-updater-ui-test.cjs',root/'www/luci-static/resources/view/system/nexelia_update.js'],check=True)
  luci=(root/'etc/config/luci').read_text();menu=root/'usr/share/luci/menu.d/luci-nexelia-dashboard.json'
  if audit['flavour']=='owc':
   assert "mediaurlbase '/luci-static/bootstrap'" in luci
   assert not menu.exists()
   assert "DISTRIB_ID='OpenWrt'" in (root/'etc/openwrt_release').read_text()
  else:
   assert "mediaurlbase '/luci-static/nexelia'" in luci and menu.is_file()
   assert "DISTRIB_ID='NexeliaWRT'" in (root/'etc/openwrt_release').read_text()
  updater=(root/'usr/libexec/nexelia-update').read_text()
  assert '/'+audit['channel']+"'" in updater
  assert audit['target']+'/xrx500' in updater
  trust=next(x.split('=',1)[1] for x in updater.splitlines() if x.startswith('trust='))
  assert (root/trust.lstrip('/')).is_file()
  subprocess.run(['/bin/sh','-n',root/'usr/libexec/nexelia-update'],check=True)
  for folder in ('usr/share/luci/menu.d','usr/share/rpcd/acl.d'):
   for p in (root/folder).glob('*.json'):json.loads(p.read_text())
  assert (root/'etc/uci-defaults/92-ax50-release-profile').stat().st_mode & 0o111
  assert not (root/'etc/config/network').exists() and not (root/'etc/config/wireless').exists()
  assert next(x for x in (root/'etc/shadow').read_text().splitlines() if x.startswith('root:')).split(':')[1]==''
  print('PASS',image.name,'QEMU MIPS HA, updater UI, product/target/channel/key, menu/ACL JSON and pristine settings',flush=True)
