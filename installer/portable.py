"""Portable host crypto and SSH transport for the AX50 installer.

This replaces only the host-specific subprocess adapters in engine.py.
The firmware parser, bank selection, UBI writes and read-back checks stay in
the tested engine.
"""

from __future__ import annotations

import atexit
import base64
import os
import shutil
import socket
import subprocess
import tempfile
import time
from pathlib import Path

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import paramiko

_TEMP_DIRS: set[str] = set()


def cleanup_temp_dirs() -> None:
    for folder in tuple(_TEMP_DIRS):
        shutil.rmtree(folder, ignore_errors=True)
        _TEMP_DIRS.discard(folder)


def _cipher(key: bytes, iv: bytes) -> Cipher:
    return Cipher(algorithms.AES(key), modes.CBC(iv))


def _encrypt(data: bytes, key: bytes, iv: bytes) -> bytes:
    padder = padding.PKCS7(128).padder()
    padded = padder.update(data) + padder.finalize()
    encryptor = _cipher(key, iv).encryptor()
    return encryptor.update(padded) + encryptor.finalize()


def _decrypt(data: bytes, key: bytes, iv: bytes, *, allow_unpadded: bool = False) -> bytes:
    decryptor = _cipher(key, iv).decryptor()
    plain = decryptor.update(data) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    try:
        return unpadder.update(plain) + unpadder.finalize()
    except ValueError:
        if allow_unpadded:
            return plain
        raise


def aes128_cbc_encrypt_b64(plaintext: str, key_ascii: str, iv_ascii: str) -> str:
    return base64.b64encode(_encrypt(plaintext.encode(), key_ascii.encode(), iv_ascii.encode())).decode()


def aes128_cbc_decrypt_b64(cipher_b64: str, key_ascii: str, iv_ascii: str) -> str:
    plain = _decrypt(base64.b64decode(cipher_b64), key_ascii.encode(), iv_ascii.encode())
    return plain.decode("utf-8", "replace")


def aes256_cbc_encrypt(data: bytes, *, key_hex: str, iv_hex: str) -> bytes:
    return _encrypt(data, bytes.fromhex(key_hex), bytes.fromhex(iv_hex))


def aes256_cbc_decrypt(data: bytes, *, key_hex: str, iv_hex: str) -> bytes:
    return _decrypt(data, bytes.fromhex(key_hex), bytes.fromhex(iv_hex), allow_unpadded=True)


def create_unlock_credentials() -> tuple[str, str, str, str]:
    folder = tempfile.mkdtemp(prefix="ax50-unlock-")
    os.chmod(folder, 0o700)
    _TEMP_DIRS.add(folder)
    atexit.register(cleanup_temp_dirs)
    key_path = os.path.join(folder, "id_rsa")
    key = paramiko.RSAKey.generate(2048)
    key.write_private_key_file(key_path)
    if os.name != "nt":
        os.chmod(key_path, 0o600)
    pub = f"{key.get_name()} {key.get_base64()} ax50-temporary"
    return folder, key_path, pub, ""


class RouterSSH:
    """Paramiko adapter matching engine.RouterSSH's small interface."""

    def __init__(self, ip: str, user: str = "root", port: int = 22,
                 identity_file: str | None = None):
        self.ip, self.user, self.port = ip, user, port
        self.identity_file = identity_file
        self.askpass_script: str | None = None
        self.client: paramiko.SSHClient | None = None

    def is_port_open(self, timeout: float = 3.0) -> bool:
        try:
            with socket.create_connection((self.ip, self.port), timeout=timeout):
                return True
        except OSError:
            return False

    def try_open_master(self, batch_mode: bool = False) -> bool:
        if self.client:
            self.client.close()
            self.client = None
        client = paramiko.SSHClient()
        temporary_stock_key = bool(
            self.identity_file and Path(self.identity_file).parent.name.startswith("ax50-unlock-")
        )
        base = os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_STATE_HOME")
        if not base:
            base = os.path.join(os.path.expanduser("~"), ".local", "state")
        host_file = Path(base) / "nexelia-ax50" / "known_hosts"
        host_file.parent.mkdir(parents=True, exist_ok=True)
        if not host_file.exists():
            host_file.touch(mode=0o600)
        if os.name != "nt":
            os.chmod(host_file, 0o600)
        # Stock regenerates its Dropbear host key after config restore. This
        # one-time SSH server is created by the authenticated Web UI unlock;
        # do not pin its key as a persistent OpenWrt identity.
        if not temporary_stock_key:
            client.load_host_keys(str(host_file))
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        opts = dict(hostname=self.ip, port=self.port, username=self.user,
                    timeout=15, banner_timeout=15, auth_timeout=15,
                    allow_agent=True, look_for_keys=self.identity_file is None)
        if self.identity_file:
            if temporary_stock_key:
                opts["pkey"] = paramiko.RSAKey.from_private_key_file(self.identity_file)
                opts["disabled_algorithms"] = {"pubkeys": ["rsa-sha2-256", "rsa-sha2-512"]}
            else:
                opts["key_filename"] = self.identity_file
        elif not batch_mode:
            opts["password"] = ""
        try:
            client.connect(**opts)
            stdin, stdout, stderr = client.exec_command("echo AX50_OK", timeout=10)
            stdin.close()
            if stdout.read().strip() != b"AX50_OK" or stdout.channel.recv_exit_status() != 0:
                client.close()
                return False
        except (OSError, paramiko.SSHException, TimeoutError, EOFError):
            client.close()
            return False
        self.client = client
        return True

    def close_master(self) -> None:
        if self.client:
            self.client.close()
            self.client = None

    def run(self, remote_cmd: str, input_bytes: bytes | None = None,
            check: bool = True) -> subprocess.CompletedProcess:
        if not self.client or not self.client.get_transport() or not self.client.get_transport().is_active():
            raise RuntimeError("SSH connection is not active")
        command = f"PATH=/usr/sbin:/usr/bin:/sbin:/bin:$PATH; {remote_cmd}"
        channel = self.client.get_transport().open_session(timeout=12)
        channel.settimeout(180)
        channel.exec_command(command)
        if input_bytes:
            channel.sendall(input_bytes)
        channel.shutdown_write()
        out, err = bytearray(), bytearray()
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            if channel.recv_ready():
                out.extend(channel.recv(65536))
            if channel.recv_stderr_ready():
                err.extend(channel.recv_stderr(65536))
            if channel.exit_status_ready() and not channel.recv_ready() and not channel.recv_stderr_ready():
                break
            time.sleep(0.005)
        else:
            channel.close()
            raise TimeoutError("Remote command timed out")
        code = channel.recv_exit_status()
        channel.close()
        result = subprocess.CompletedProcess(command, code, bytes(out), bytes(err))
        if check and code:
            raise RuntimeError(f"Remote command failed (exit {code}): {remote_cmd}\n"
                               f"{result.stderr.decode('utf-8', 'replace')[:500]}")
        return result


def install(engine) -> None:
    """Use portable adapters in a private imported engine module."""
    engine.PORTABLE_TRANSPORT = True
    engine.RouterSSH = RouterSSH
    engine._create_unlock_credentials = create_unlock_credentials
    engine.aes128_cbc_encrypt_b64 = aes128_cbc_encrypt_b64
    engine.aes128_cbc_decrypt_b64 = aes128_cbc_decrypt_b64
    engine.aes256_cbc_encrypt = lambda data: aes256_cbc_encrypt(
        data, key_hex=engine.TPLINK_CFG_KEY_HEX, iv_hex=engine.TPLINK_CFG_IV_HEX)
    engine.aes256_cbc_decrypt = lambda data: aes256_cbc_decrypt(
        data, key_hex=engine.TPLINK_CFG_KEY_HEX, iv_hex=engine.TPLINK_CFG_IV_HEX)
