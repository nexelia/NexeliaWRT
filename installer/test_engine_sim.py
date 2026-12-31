#!/usr/bin/env python3
"""Hermetic control-flow test of flash-fullimage.py. Never opens a socket or device."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

SCRIPT = Path(__file__).with_name('engine.py')
ROOT = Path(__file__).parent / 'images'
SPEC = importlib.util.spec_from_file_location('ax50_flasher', SCRIPT)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
import portable
portable.install(MOD)


def run_case(
    image,
    running,
    dry=False,
    locked=False,
    env_writable=True,
    firmware_data=None,
    expected_sha256=None,
):
    volumes = {'kernelA': ('/dev/ubi0_0', 25 * 126976),
               'rootfsA': ('/dev/ubi0_1', 215 * 126976),
               'kernelB': ('/dev/ubi0_2', 25 * 126976),
               'rootfsB': ('/dev/ubi0_3', 215 * 126976)}
    env = MOD.build_uboot_env({'ethaddr': '02:00:00:00:00:01',
                               'active_bank': running,
                               'bootcmd': 'run flash_flash'}, 1)
    store = {'ubootconfigA': env, 'ubootconfigB': env}
    writes = []
    if firmware_data is None:
        expected_root, expected_kernel, _, _ = MOD.unpack_and_verify_fullimage(str(image))
    else:
        expected_root, expected_kernel, _, _ = MOD.unpack_and_verify_fullimage_bytes(
            firmware_data, str(image)
        )

    class FakeSSH:
        def __init__(self, *args, **kwargs):
            self.connected = not locked
            self.identity_file = None
            self.askpass_script = None
        def is_port_open(self, timeout=0): return self.connected
        def try_open_master(self, batch_mode=False): return self.connected
        def close_master(self): pass
        def run(self, cmd, input_bytes=None, check=True):
            def response(data=b''):
                return SimpleNamespace(stdout=data, stderr=b'', returncode=0)
            if '---MTD---' in cmd:
                listing = ''.join(f'ubi0_{v.split("_")[-1]}:{n}:126976:{cap//126976}\n'
                                  for n, (v, cap) in volumes.items())
                raw = (f'console=ttyLTQ0 rootfs{running} active_bank={running}\n---MTD---\n'
                       'mtd0: 00040000 00020000 "ubootconfigA"\n'
                       'mtd1: 00040000 00020000 "ubootconfigB"\n'
                       'mtd2: 08000000 00020000 "system_sw"\n---UBI---\n'
                       + listing + '---MOUNT---\n'
                       + f'/dev/ubiblock0_{1 if running == "A" else 3} /rom squashfs ro 0 0\n')
                return response(raw.encode())
            if cmd.startswith('cat /sys/class/mtd/') and cmd.endswith('/flags'):
                return response(b'0x400\n' if env_writable else b'0x0\n')
            if cmd.startswith('for v in /sys/class/ubi/ubi0_*'):
                return response(''.join(f'{v.split("/")[-1]}:{n}:126976:{cap//126976}\n'
                                        for n, (v, cap) in volumes.items()).encode())
            if cmd.startswith('dd if=/dev/mtd'):
                part = 'ubootconfigA' if '/dev/mtd0' in cmd else 'ubootconfigB'
                data = store[part]
                return response(data[:16384] if 'bs=16384' in cmd else data)
            if cmd.startswith('ubiupdatevol '):
                dev = cmd.split()[1]
                writes.append(('ubi', dev, len(input_bytes or b'')))
                store[dev] = input_bytes
                return response()
            if cmd.startswith('cat /sys/class/ubi/'):
                target = 'A' if '/dev/ubi0_0' in cmd else 'B'
                k = store.get(volumes[f'kernel{target}'][0], b'')
                r = store.get(volumes[f'rootfs{target}'][0], b'')
                return response(('0\n0\n0\n0\n'+hashlib.md5(k).hexdigest()+'\n'
                                 +hashlib.md5(r).hexdigest()+'\n').encode())
            if cmd.startswith('cat > /tmp/ubootconfig'):
                part = 'ubootconfigA' if 'ubootconfigA' in cmd else 'ubootconfigB'
                store[part] = input_bytes
                writes.append(('env', part, len(input_bytes or b'')))
                return response()
            if 'reboot' in cmd:
                writes.append(('reboot',))
                return response()
            raise AssertionError('Unexpected command '+cmd[:100])

    def fake_unlock(ip, password, ssh):
        writes.append(('restore-config',))
        ssh.connected = True
        original = private_backups / 'original-stock.bin'
        original.write_bytes(b'original-stock')
        return '/tmp/fake', str(original), 'test-secret'

    class FakeWebClient:
        def __init__(self, ip): pass
        def login(self, password):
            assert password == 'test-secret'
        def upload_config_restore(self, backup):
            assert backup == b'original-stock'
            writes.append(('restore-original',))
            return '{}'

    def fake_credentials(): return ('/tmp/fake', '/tmp/fake/key', 'fake-key', '/tmp/fake/askpass')
    with tempfile.TemporaryDirectory() as td, contextlib.chdir(td):
        private_backups = Path(td) / 'backups'
        private_backups.mkdir(mode=0o700)
        argv = ['flash-fullimage.py', '192.0.2.1', str(image)]
        if dry: argv.append('--dry-run')
        output = io.StringIO()
        with patch.object(MOD, 'RouterSSH', FakeSSH), patch.object(MOD, 'TPLinkWebClient', FakeWebClient), patch.object(MOD, 'private_backup_dir', lambda: str(private_backups)), patch.object(MOD, '_create_unlock_credentials', fake_credentials), patch.object(MOD, '_telnet_bootstrap_ssh', lambda *a, **k: False), patch.object(MOD, 'unlock_stock_ssh_via_webui', fake_unlock), patch.object(sys, 'argv', argv), contextlib.redirect_stdout(output):
            try:
                status = MOD.main(
                    firmware_data=firmware_data,
                    expected_sha256=expected_sha256,
                )
                error = None
            except SystemExit as exc:
                status = exc.code
                error = str(exc)
    chosen = next((p for p in writes if p[:2] == ('ubi', volumes['kernelA'][0])), None)
    chosen = 'A' if chosen else 'B' if any(p[:2] == ('ubi', volumes['kernelB'][0]) for p in writes) else None
    if chosen:
        assert store[volumes[f'kernel{chosen}'][0]] == expected_kernel
        assert store[volumes[f'rootfs{chosen}'][0]] == expected_root
    if locked and not dry:
        assert ('restore-original',) in writes
    return {'running': running, 'locked': locked, 'dry_run': dry, 'env_writable': env_writable, 'result': status,
            'error': error, 'chosen': chosen, 'writes': writes,
            'env_active': MOD.parse_uboot_env(store['ubootconfigA'])[2].get('active_bank'),
            'image': image.name}


def main():
    all_results = []
    catalog = json.loads((ROOT.parent / 'catalog.json').read_text())['images']
    for item in catalog:
        image = ROOT / item['filename']
        for running in ('A', 'B'):
            all_results.append(run_case(image, running, locked=False))
        all_results.append(run_case(image, 'A', dry=True, locked=True))
        all_results.append(run_case(image, 'B', dry=False, locked=True))
        blocked = run_case(image, 'A', env_writable=False)
        assert blocked['chosen'] is None and not blocked['writes']
        assert 'read-only' in blocked['error']
        all_results.append(blocked)
    assert len(all_results) == 5 * len(catalog), 'Expected five scenarios per image'

    image = ROOT / catalog[0]['filename']
    snapshot = image.read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        candidate = Path(tmp) / image.name
        candidate.write_bytes(snapshot)
        replacement = Path(tmp) / 'attacker.img'
        replacement.write_bytes(b'attacker-controlled replacement')
        replacement.replace(candidate)
        retained = run_case(
            candidate,
            'A',
            firmware_data=snapshot,
            expected_sha256=hashlib.sha256(snapshot).hexdigest(),
        )
    assert retained['result'] == 0 and retained['chosen'] == 'B'
    assert any(write[:2] == ('ubi', '/dev/ubi0_2') for write in retained['writes'])

    rejected = run_case(
        image,
        'A',
        firmware_data=snapshot,
        expected_sha256='0' * 64,
    )
    assert rejected['chosen'] is None and not rejected['writes']
    assert 'verified catalog SHA-256' in rejected['error']


    for row in all_results:
        print(row['image'], row['running'], 'dry' if row['dry_run'] else 'write',
              row['result'], row['chosen'], row['env_active'], row['writes'])
    print('snapshot replacement', retained['result'], retained['chosen'], retained['writes'])
    print('digest mismatch rejected', rejected['error'])

if __name__ == '__main__': main()
