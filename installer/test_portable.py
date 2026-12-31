"""Check temporary stock SSH keys do not inherit a stale pinned host key."""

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
        temporary_key = Path(tmp) / "ax50-unlock-test" / "id_rsa"
        temporary_key.parent.mkdir()
        with patch.object(portable.paramiko, "SSHClient", FakeClient), \
             patch.object(portable.paramiko.RSAKey, "from_private_key_file", return_value=object()):
            with patch.dict("os.environ", {"XDG_STATE_HOME": tmp}):
                stock = engine.RouterSSH("192.0.2.1", identity_file=str(temporary_key))
                assert stock.try_open_master(batch_mode=True)
                assert not FakeClient.instances[-1].loaded
                assert FakeClient.instances[-1].options["disabled_algorithms"]["pubkeys"] == [
                    "rsa-sha2-256", "rsa-sha2-512"
                ]
                stock.close_master()

                regular = engine.RouterSSH("192.0.2.2", identity_file=str(Path(tmp) / "my-key"))
                assert regular.try_open_master(batch_mode=True)
                assert FakeClient.instances[-1].loaded
                regular.close_master()
    print("PASS temporary stock host key is not pinned")


if __name__ == "__main__":
    main()
