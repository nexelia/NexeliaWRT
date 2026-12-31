#!/usr/bin/env python3
"""Fail closed on reviewed AX50 release composition, without running a router."""
import argparse
from pathlib import Path
import subprocess

def check(root, apk, arch):
    root = Path(root)
    packages = set(subprocess.check_output([str(apk), '--root', str(root), '--arch', arch,
        '--no-network', '--repositories-file', '/dev/null', 'info'], text=True).splitlines())
    denied = {'ead', 'unetmsg', 'freeradius', 'freeradius3', 'radius',
              'kmod-ltq-deu-vr9', 'kmod-ltq-deu-ar9', 'kmod-ltq-deu-danube'}
    blocked = packages & denied | {name for name in packages if name.startswith('freeradius') or name == 'hostapd-radius'}
    assert not blocked, f'Unreviewed packages: {blocked}'
    assert {'ucert', 'usign'} <= packages, 'Mandatory signature verifier missing'
    for path in ('usr/sbin/ead','usr/bin/unetmsg','usr/sbin/unetmsgd',
                 'etc/radius.clients','etc/radius.config','etc/init.d/radius','usr/sbin/hostapd-radius'):
        assert not (root/path).exists(), f'Unexpected service: {path}'
    assert not list((root/'lib/modules').rglob('*deu*.ko')), 'DEU accelerator is excluded'
    assert list((root/'etc/ax50/keys').iterdir()), 'Firmware trust missing'
    assert (root/'usr/bin/ucert').is_file(), 'Signature verifier executable missing'
    signature = (root/'lib/upgrade/fwtool.sh').read_text()
    assert '/etc/ax50/keys' in signature and '|| return 1' in signature
    upgrade = (root/'sbin/sysupgrade').read_text()
    assert 'mktemp -d /tmp/ax50.' in upgrade and 'umask 077' in upgrade
    assert 'IMAGE="$upgrade_dir/image"' in upgrade
    print('PASS', root.name, 'excluded services, signatures and private image staging')

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('root');p.add_argument('--apk',required=True)
    p.add_argument('--arch',required=True);a=p.parse_args();check(a.root,a.apk,a.arch)
