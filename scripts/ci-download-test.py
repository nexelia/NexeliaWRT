#!/usr/bin/env python3
"""Exercise partial transfers and checksum failures without accessing the network."""
import hashlib,json,os,subprocess,tempfile
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);bin=root/'bin';bin.mkdir();out=root/'out';out.mkdir()
    curl=bin/'curl';curl.write_text('''#!/usr/bin/python3
import os,sys
from pathlib import Path
if '--version' in sys.argv:
 print('curl fixture');raise SystemExit(0)
p=Path(os.environ['ATTEMPT']);n=int(p.read_text())+1 if p.exists() else 1;p.write_text(str(n))
if n==1:
 sys.stdout.buffer.write(b'partial response');raise SystemExit(18)
if n==2:
 sys.stdout.buffer.write(b'wrong complete response');raise SystemExit(0)
sys.stdout.buffer.write(b'correct complete response')
''');curl.chmod(0o755)
    mkhash=bin/'mkhash';mkhash.write_text('#!/usr/bin/python3\nimport hashlib,sys\nprint(hashlib.new(sys.argv[1],sys.stdin.buffer.read()).hexdigest())\n');mkhash.chmod(0o755)
    env={**os.environ,'PATH':str(bin)+':'+os.environ['PATH'],'ATTEMPT':str(root/'attempt'),'MKHASH':str(mkhash),'TOPDIR':str(root),'DOWNLOAD_TOOL_CUSTOM':'curl','DOWNLOAD_CHECK_CERTIFICATE':'y'}
    digest=hashlib.sha256(b'correct complete response').hexdigest()
    result=subprocess.run(['perl',repo/'scripts/download.pl',out,'source.tar.zst',digest,'source.tar.zst','https://fixture.invalid'],env=env,capture_output=True,timeout=30)
    assert result.returncode==0,result.stderr.decode()
    assert (out/'source.tar.zst').read_bytes()==b'correct complete response'
    assert (root/'attempt').read_text()=='3'
    assert not list(out.glob('*.dl')) and not list(out.glob('*.hash'))
    print('PASS: incomplete download discarded, wrong checksum rejected, fresh third response accepted')
