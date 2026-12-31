#!/usr/bin/env python3
"""Run the actual CI manifest step against TLS, truncation, HTTP 500 and changing ETags."""
import http.server,os,socket,ssl,subprocess,tempfile,textwrap,threading
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
source=(repo/'.github/workflows/ci-build.yml').read_text()
start=source.index('        run: |',source.index('      - name: Parse toolchain file'))+len('        run: |\n')
end=source.index('\n      - name:',start)
script=textwrap.dedent(source[start:end]).replace('./openwrt/scripts/ci-fetch.sh',str(repo/'scripts/ci-fetch.sh'))
payload=(('a'*64)+'  openwrt-toolchain-fixture.tar.zst\n'+('b'*1024+'\n')*2048).encode()
changed=payload.replace(b'b',b'c')
class Handler(http.server.BaseHTTPRequestHandler):
    requests=0;mode='resume';ranges=[]
    def log_message(self,*args):pass
    def do_GET(self):
        Handler.requests+=1;Handler.ranges.append(self.headers.get('Range'))
        if Handler.mode=='500' and Handler.requests==1:
            self.send_response(500);self.send_header('Content-Length','0');self.end_headers();return
        data=changed if Handler.mode=='changed' and Handler.requests>1 else payload
        etag='"new"' if Handler.mode=='changed' and Handler.requests>1 else '"fixture"'
        offset=0
        if self.headers.get('Range') and self.headers.get('If-Range')==etag:
            offset=int(self.headers['Range'].split('=')[1].split('-')[0]);self.send_response(206)
            self.send_header('Content-Range',f'bytes {offset}-{len(data)-1}/{len(data)}')
        else:self.send_response(200)
        self.send_header('ETag',etag);self.send_header('Content-Length',str(len(data)-offset));self.end_headers()
        if (Handler.requests==1 and Handler.mode!='500') or (Handler.mode=='many' and Handler.requests<=10):
            self.wfile.write(data[offset:offset+1024]);self.wfile.flush();self.connection.shutdown(socket.SHUT_RDWR);self.connection.close()
        else:
            try:self.wfile.write(data[offset:])
            except (BrokenPipeError,ConnectionResetError):pass
with tempfile.TemporaryDirectory() as d:
    root=Path(d);cert=root/'cert.pem';key=root/'key.pem'
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost','-keyout',key,'-out',cert],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    server=http.server.HTTPServer(('127.0.0.1',0),Handler)
    context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);context.load_cert_chain(cert,key)
    server.socket=context.wrap_socket(server.socket,server_side=True)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        text=script.replace('${{ env.SUMS_FILE }}','https://localhost:'+str(server.server_port)+'/sha256sums')
        for mode in ('resume','500','changed','many'):
            work=root/mode;work.mkdir();Handler.requests=0;Handler.mode=mode;Handler.ranges=[]
            path=work/'step.sh';path.write_text(text)
            env={**os.environ,'RUNNER_TEMP':str(work),'GITHUB_OUTPUT':str(work/'outputs'),'GITHUB_ENV':str(work/'env'),'CURL_CA_BUNDLE':str(cert)}
            r=subprocess.run(['bash','-e','-o','pipefail',path],env=env,capture_output=True,timeout=30)
            assert r.returncode==0,r.stderr.decode()
            assert Handler.requests==({'changed':3,'many':11}.get(mode,2)),(mode,Handler.requests,r.stderr)
            expected=changed if mode=='changed' else payload
            assert (work/'toolchain.sha256sums').read_bytes()==expected
            assert 'TOOLCHAIN_FILE=openwrt-toolchain-fixture.tar.zst' in (work/'env').read_text()
            if mode=='resume':assert Handler.ranges==[None,'bytes=1024-']
            if mode=='many':assert Handler.ranges==[None]+[f'bytes={i*1024}-' for i in range(1,11)]
            print('PASS actual CI step:',mode,'trusted TLS and complete manifest; no mixed responses')
        Handler.requests=0;Handler.mode='resume';Handler.ranges=[]
        env={**os.environ,'CURL_CA_BUNDLE':str(cert)}
        r=subprocess.run([repo/'scripts/fetch-openwrt-mirror.sh','https://localhost:'+str(server.server_port)+'/source.tar.zst'],env=env,capture_output=True,timeout=30)
        assert r.returncode==0 and r.stdout==payload,r.stderr.decode()
        assert Handler.requests==2
        print('PASS source-mirror wrapper emits complete bytes once; progress stays on stderr')

    finally:server.shutdown();server.server_close();thread.join()
