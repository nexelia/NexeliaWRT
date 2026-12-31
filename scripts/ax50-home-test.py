#!/usr/bin/env python3
"""Exercise the unpacked image with QEMU user mode, simulated counters and radio."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / 'root'
    shutil.copytree(sys.argv[1], root, symlinks=True)
    shutil.copyfile(shutil.which('qemu-mips'), root/'q')
    (root/'q').chmod(0o755)
    def write(path, data):
        file = root/path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(data + '\n')

    write('dev/null', '')
    write('tmp/sysinfo/board_name', 'tplink,archer-ax50-v1')
    write('proc/meminfo', 'MemTotal: 1000 kB\nMemAvailable: 600 kB')
    write('proc/loadavg', '0.40 0 0')
    write('proc/uptime', '700.3 500')
    for i in range(2):
        write(f'sys/class/hwmon/hwmon{i}/temp1_label', f'radio{i}_ant0')
        write(f'sys/class/hwmon/hwmon{i}/temp1_input', str(49000+i*1000))
    for port in range(1,5):
        write(f'sys/class/net/lan{port}/carrier', str(port%2))
        write(f'sys/class/net/lan{port}/speed', '1000')
    for direction in ['rx','tx']:
        write(f'sys/class/net/wlan1/statistics/{direction}_bytes', '5000000000')
    (root/'sys/class/net/phy0-ap0').mkdir()
    # User-mode QEMU needs explicit dispatch for each MIPS child without binfmt.
    pre = ''.join(f'{a}() {{ /q /bin/busybox {a} "$@"; }}\n' for a in ('cat','head','awk','grep'))
    write('test', pre + r"""
uci() { /q /sbin/uci "$@"; }
sleep() { echo 'cpu 120 0 0 180' > /proc/stat; }
iw() {
    case "$3" in
      link) printf 'signal: -58 dBm\nrx bitrate: 250 MBit/s\ntx bitrate: 95 MBit/s\n' ;;
      info) echo ' type AP' ;;
      station) printf 'Station 02:00:00:00:00:01\n signal: -43 dBm\n rx bytes: 42\n tx bytes: 84\n' ;;
    esac
}
. /www/cgi-bin/nexelia-ax50
""")
    # Always exercise the new source, not a stale image copy.
    shutil.copyfile(Path(__file__).resolve().parents[1]/'package/nexelia/luci-app-ax50-home/files/www/cgi-bin/nexelia-ax50', root/'www/cgi-bin/nexelia-ax50')
    token = 'a' * 64
    peer = '10.23.45.6'
    def read(**changes):
        write('proc/stat', 'cpu 100 0 0 100')
        env = dict(REMOTE_ADDR=peer, REQUEST_METHOD='GET', HTTPS='on', HTTP_AUTHORIZATION='Bearer '+token)
        env.update(changes)
        result = subprocess.check_output(['/usr/bin/unshare','-Ur','/usr/sbin/chroot',root,
                                         '/q','/bin/sh','/test'], env=env, timeout=20)
        headers, body = result.split(b'\r\n\r\n')
        if b'403' in headers:
            assert json.loads(body) == {}
            return None
        return json.loads(body)

    def config(enabled, clients, server=peer):
        write('etc/config/ax50_home', f"config telemetry 'main'\n option enabled '{enabled}'\n"
              f" option server '{server}'\n option clients '{clients}'\n option token '{token}'")
    assert read() is None
    config(1,0)
    assert read(HTTPS='') is None
    assert read(HTTP_AUTHORIZATION='') is None
    assert read(HTTP_AUTHORIZATION='Bearer '+'b'*64) is None
    assert read(HTTPS='', HTTP_X_FORWARDED_PROTO='https') is None
    assert read(REQUEST_METHOD='POST') is None
    assert read(QUERY_STRING='token='+token) is None
    assert read(REMOTE_ADDR='10.23.45.7') is None
    assert read(HTTP_X_FORWARDED_FOR=peer) is None
    expected = dict(cpu=20, ram=40, uptime=700, load=0.4, radio0=49, radio1=50,
                    lan1=1000, lan2=0, lan3=1000, lan4=0, signal=-58, clients=1,
                    rx_rate=250, tx_rate=95, rx_bytes=5000000000, tx_bytes=5000000000)
    actual = read()
    assert actual == expected, actual
    config(1,1)
    expected['stations'] = [dict(mac='02:00:00:00:00:01',signal=-43,rx=42,tx=84,band='2,4 GHz')]
    assert read(REMOTE_ADDR='::ffff:'+peer) == expected
    config(0,1)
    assert read() is None
    print('OK: MIPS, UCI, 16 readings, station opt-in, TLS/token authentication, source filtering and disable')
