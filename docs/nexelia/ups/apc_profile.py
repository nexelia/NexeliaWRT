"""Generate offline examples only. Never write into /etc or contact the router."""
import argparse, ipaddress, re
from pathlib import Path

def generate(usb, host, ha):
    if not re.fullmatch(r'051d:[0-9a-f]{4}', usb.lower()):
        raise ValueError('Expected an APC USB ID 051d:xxxx verified on the device')
    ips = [ipaddress.IPv4Address(x) for x in (host,ha)]
    if ips[0] == ips[1] or any(not x.is_private or x.is_loopback or x.is_link_local
            or x.is_multicast or x.is_unspecified or x.is_reserved for x in ips):
        raise ValueError('Use distinct private IPv4 addresses')
    return (f"""config driver 'apc'
    option driver 'usbhid-ups'
    option port 'auto'
    option vendorid '051d'
    option productid '{usb.lower()[5:]}'

config listen_address
    option address '127.0.0.1'
    option port '3493'

config listen_address
    option address '{host}'
    option port '3493'
""", f"""chain ax50_nut_input {{
    type filter hook input priority -5; policy accept;
    iifname "lo" tcp dport 3493 accept
    iifname "br-lan" ip saddr {ha} ip daddr {host} tcp dport 3493 accept
    tcp dport 3493 drop
}}
""")

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('usb','host','ha','out'):
        p.add_argument('--'+key, required=True)
    a = p.parse_args()
    pair=generate(a.usb,a.host,a.ha)
    out=Path(a.out).resolve()
    if not out.is_relative_to(Path.cwd().resolve()) or out.is_relative_to('/etc'):
        p.error('Choose a new directory below the current working directory')
    out.mkdir()
    for name,data in zip(('nut_server.example','90-ax50-nut.nft.example'), pair):
        (out/name).write_text(data)
