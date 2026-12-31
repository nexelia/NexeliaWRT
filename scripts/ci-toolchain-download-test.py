#!/usr/bin/env python3
"""Run the actual CI manifest step against TLS with a deliberately broken first response."""
import http.server,os,socket,ssl,subprocess,tempfile,textwrap,threading
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
source=(repo/'.github/workflows/ci-build.yml').read_text()
start=source.index('        run: |',source.index('      - name: Parse toolchain file'))+len('        run: |\n')
end=source.index('\n      - name:',start)
script=textwrap.dedent(source[start:end])
payload=(('a'*64)+'  openwrt-toolchain-fixture.tar.zst\n'+('b'*1024+'\n')*2048).encode()
class Handler(http.server.BaseHTTPRequestHandler):
    requests=0
    def log_message(self,*args):pass
    def do_GET(self):
        Handler.requests+=1
        self.send_response(200);self.send_header('Content-Length',str(len(payload)));self.end_headers()
        if Handler.requests==1:
            self.wfile.write(payload[:1024]);self.wfile.flush();self.connection.shutdown(socket.SHUT_RDWR);self.connection.close()
        else:self.wfile.write(payload)
with tempfile.TemporaryDirectory() as d:
    root=Path(d);cert=root/'cert.pem';key=root/'key.pem'
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost','-keyout',key,'-out',cert],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    server=http.server.HTTPServer(('127.0.0.1',0),Handler)
    context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);context.load_cert_chain(cert,key)
    server.socket=context.wrap_socket(server.socket,server_side=True)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        script=script.replace('${{ env.SUMS_FILE }}','https://localhost:'+str(server.server_port)+'/sha256sums')
        path=root/'step.sh';path.write_text(script)
        env={**os.environ,'RUNNER_TEMP':str(root),'GITHUB_OUTPUT':str(root/'outputs'),'GITHUB_ENV':str(root/'env'),'CURL_CA_BUNDLE':str(cert)}
        r=subprocess.run(['bash','-e','-o','pipefail',path],env=env,capture_output=True,timeout=30)
        assert r.returncode==0,r.stderr.decode()
        assert Handler.requests==2,Handler.requests
        assert (root/'toolchain.sha256sums').read_bytes()==payload
        assert 'TOOLCHAIN_FILE=openwrt-toolchain-fixture.tar.zst' in (root/'env').read_text()
        print('PASS actual CI step: trusted TLS, partial transfer retried, complete manifest parsed once')
    finally:server.shutdown();server.server_close();thread.join()
