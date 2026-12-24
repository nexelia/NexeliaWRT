#!/usr/bin/env python3
"""Install a locally authenticated RTM channel on the existing Nexelia Git host.

Run as root, with the prepared bundle as the argument. Publish stable.txt last.
"""
import hashlib,os,re,shutil,subprocess,sys
from pathlib import Path
assert os.geteuid()==0
assert subprocess.check_output(['hostname'],text=True).strip()=='srv1.nexelia.pl'
src=Path(sys.argv[1]); line=(src/'stable.txt').read_text().splitlines()[0].split()
assert len(line)==8 and line[:5]==['NEXELIA-1','ax50-v1-eu','intel-mips/xrx500','AB','stable']
version,size,digest=line[5:]
assert re.fullmatch(r'20\d{2}\.\d{2}\.\d{2}-RTM\.\d{2}',version)
assert re.fullmatch('[a-f0-9]{64}',digest)
image=src/(digest+'.bin'); assert image.stat().st_size==int(size)
assert hashlib.sha256(image.read_bytes()).hexdigest()==digest
web=Path('/var/lib/nexelia-wrt-updates/nexelia/NexeliaWRT/updates')
assert (web/'firmware.pub').read_bytes()==(src/'firmware.pub').read_bytes()
dest=web/'ax50-v1-eu/nexeliawrt'; assert dest.is_dir()
if (dest/'stable.txt').exists():
 old=(dest/'stable.txt').read_text().splitlines()[0].split()[5]
 assert old<version, 'Refuse replacing an existing release or rolling back'
assert not (dest/version).exists()
subprocess.run(['systemctl','is-active','--quiet','nginx'],check=True)
os.chmod(src,0o755)
for p in src.iterdir(): assert p.is_file() and not p.is_symlink();os.chmod(p,0o644)
shutil.copytree(src,dest/version)
os.link(dest/version/image.name,dest/image.name)
notes=[digest+'.notes',digest+'.notes.sig']
assert all((src/n).is_file() for n in notes) or all(not (src/n).exists() for n in notes)
for name in notes:
 if (dest/version/name).is_file():os.link(dest/version/name,dest/name)
shutil.copyfile(dest/version/'stable.txt',dest/'stable.next')
os.chmod(dest/'stable.next',0o644)
os.replace(dest/'stable.next',dest/'stable.txt')
print('Published',version,digest)
