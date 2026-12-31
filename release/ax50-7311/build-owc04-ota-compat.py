#!/usr/bin/env python3
"""Build a signed OWC.04 public-key path alias; no router access."""
import argparse,hashlib,os,shutil,subprocess,tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--tools',type=Path,required=True);p.add_argument('--keys',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert os.geteuid()!=0 and not a.output.exists()
source=Path(__file__).parent/'owc04-ota-compat/pre-install'
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp)/'root';directory=root/'etc/ax50/keys';directory.mkdir(parents=True)
 (directory/'cccb68627c66a05a').symlink_to('ecf211b8430a9f3c')
 records=root/'lib/apk/packages';records.mkdir(parents=True)
 (records/'ax50-owc04-ota-compat.list').write_text('/etc/ax50/keys/cccb68627c66a05a\n')
 subprocess.run([a.tools/'fakeroot','--','sh','-ec','chown -hR 0:0 "$1"; shift; exec "$@"','mkpkg',root,a.tools/'apk','mkpkg','--info','name:ax50-owc04-ota-compat','--info','version:1.0.0-r1','--info','arch:noarch','--info','license:GPL-2.0-only','--info','description:OWC.04 OTA public-key path compatibility fix','--script','pre-install:'+str(source.resolve()),'--files',root,'--sign',a.keys/'private-key.pem','--output',a.output],check=True)
 subprocess.run([a.tools/'apk','--keys-dir',a.keys,'verify',a.output],check=True)
 print(hashlib.sha256(a.output.read_bytes()).hexdigest(),a.output.name)
