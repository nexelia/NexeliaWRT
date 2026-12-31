"""Portable SSH transport for the AX50 installer.

This replaces only the host-specific SSH subprocess adapter in engine.py.
The firmware parser, bank selection, UBI writes and read-back checks stay in
the tested engine.
"""

from __future__ import annotations

import os
import socket
import subprocess
import time
from pathlib import Path

import paramiko


class RouterSSH:
    """Paramiko adapter matching engine.RouterSSH's small interface."""

    def __init__(self, ip: str, user: str = "root", port: int = 22,
                 identity_file: str | None = None):
        self.ip, self.user, self.port = ip, user, port
        self.identity_file = identity_file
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
        base = os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_STATE_HOME")
        if not base:
            base = os.path.join(os.path.expanduser("~"), ".local", "state")
        host_file = Path(base) / "nexelia-ax50" / "known_hosts"
        host_file.parent.mkdir(parents=True, exist_ok=True)
        if not host_file.exists():
            host_file.touch(mode=0o600)
        if os.name != "nt":
            os.chmod(host_file, 0o600)
        client.load_host_keys(str(host_file))
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        opts = dict(hostname=self.ip, port=self.port, username=self.user,
                    timeout=15, banner_timeout=15, auth_timeout=15,
                    allow_agent=True, look_for_keys=self.identity_file is None)
        if self.identity_file:
            opts["key_filename"] = self.identity_file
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
