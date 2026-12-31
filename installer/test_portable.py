"""Check portable installs use an existing SSH identity and normal host-key handling."""

import tempfile
from pathlib import Path
from unittest.mock import patch

import engine
import portable


class FakeOutput:
    channel = type("Channel", (), {"recv_exit_status": lambda self: 0})()

    def read(self):
        return b"AX50_OK\n"


class FakeClient:
    instances = []

    def __init__(self):
        self.loaded = False
        self.options = None
        self.instances.append(self)

    def load_host_keys(self, path):
        self.loaded = True

    def set_missing_host_key_policy(self, policy):
        pass

    def connect(self, **options):
        self.options = options

    def exec_command(self, command, timeout):
        assert command == "echo AX50_OK"
        return type("Input", (), {"close": lambda self: None})(), FakeOutput(), None

    def close(self):
        pass


def main():
    portable.install(engine)
    with tempfile.TemporaryDirectory() as tmp:
        identity = Path(tmp) / "router-key"
        with patch.object(portable.paramiko, "SSHClient", FakeClient):
            with patch.dict("os.environ", {"XDG_STATE_HOME": tmp}):
                ssh = engine.RouterSSH("192.0.2.1", identity_file=str(identity))
                assert ssh.try_open_master(batch_mode=True)
                options = FakeClient.instances[-1].options
                assert FakeClient.instances[-1].loaded
                assert options["key_filename"] == str(identity)
                assert "password" not in options
                ssh.close_master()
    print("PASS portable SSH uses an existing identity")


if __name__ == "__main__":
    main()
