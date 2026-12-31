#!/usr/bin/env python3
import importlib.util,hashlib,ssl,tempfile,threading,socket,http.server,json
from pathlib import Path
from datetime import datetime,timedelta,timezone
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec
spec=importlib.util.spec_from_file_location('trust',Path(__file__).resolve().parents[1]/'release/ha/custom_components/nexelia_ax50_trust/__init__.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def certfile(root,ca=False):
 key=ec.generate_private_key(ec.SECP256R1());name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'AX50 test')]);now=datetime.now(timezone.utc)
 cert=x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-timedelta(minutes=1)).not_valid_after(now+timedelta(days=1)).add_extension(x509.BasicConstraints(ca=ca,path_length=None),critical=True).add_extension(x509.SubjectAlternativeName([x509.IPAddress(m.ipaddress.IPv4Address('192.168.1.231'))]),critical=False).sign(key,hashes.SHA256())
 path=root/('ca.pem' if ca else 'leaf.pem');path.write_bytes(cert.public_bytes(serialization.Encoding.PEM));(root/'key.pem').write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
 return path,cert.fingerprint(hashes.SHA256()).hex()
with tempfile.TemporaryDirectory() as d:
 root=Path(d);path,fp=certfile(root);pem=m.read_certificate(path,fp,'192.168.1.231')
 for args in ((path,'0'*64,'192.168.1.231'),(path,fp,'192.168.1.232')):
  try:m.read_certificate(*args)
  except ValueError:pass
  else:raise AssertionError('untrusted identity accepted')
 class Handler(http.server.BaseHTTPRequestHandler):
  def log_message(self,*a):pass
  def do_GET(self):self.send_response(200);self.end_headers();self.wfile.write(b'{"ok":true}')
 server=http.server.HTTPServer(('127.0.0.1',0),Handler);ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.load_cert_chain(path,root/'key.pem');server.socket=ctx.wrap_socket(server.socket,server_side=True);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
 def connect(c,host):
  with socket.create_connection(('127.0.0.1',server.server_port),timeout=3) as raw:
   with c.wrap_socket(raw,server_hostname=host) as s:s.sendall(b'GET / HTTP/1.0\r\n\r\n');return s.recv(4096)
 good=ssl.create_default_context();good.load_verify_locations(cadata=pem);assert b'200' in connect(good,'192.168.1.231');assert good.verify_mode==ssl.CERT_REQUIRED and good.check_hostname
 for context,host in ((ssl.create_default_context(),'192.168.1.231'),(good,'192.168.1.232')):
  try:connect(context,host)
  except ssl.SSLCertVerificationError:pass
  else:raise AssertionError('invalid TLS accepted')
 server.shutdown();server.server_close();t.join();ca,cfp=certfile(root,True)
 try:m.read_certificate(ca,cfp,'192.168.1.231')
 except ValueError:pass
 else:raise AssertionError('CA accepted')
 print('PASS pinned leaf TLS; default verification retained; wrong fingerprint/address/hostname, untrusted peer and CA rejected')
