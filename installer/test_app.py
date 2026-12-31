"""Exercise the GUI-to-engine handoff without touching a router."""

import hashlib
from pathlib import Path
import tempfile
from unittest.mock import patch

import app


def main():
    original = app.engine.main
    seen = []

    def fake_engine(args, *, firmware_data=None, expected_sha256=None):
        seen.append((args, firmware_data, expected_sha256))
        return 0

    app.engine.main = fake_engine
    try:
        for item in app.FIRMWARE:
            status = []
            image = app.verify_image(item)
            worker = app.InstallWorker("192.0.2.1", image, "sample-password", "")
            worker.done.connect(lambda ok, msg: status.append((ok, msg)))
            worker.run()
            assert status and status[0][0]
            args, firmware_data, expected_sha256 = seen[-1]
            assert args[0] == "192.0.2.1"
            assert args[1].endswith(item["filename"])
            assert args[2:] == ["--slot", "auto", "--password", "sample-password"]
            assert firmware_data is image.data
            assert expected_sha256 == item["sha256"]
            assert hashlib.sha256(firmware_data).hexdigest() == expected_sha256
            assert worker.password == ""
            print("PASS GUI handoff", item["id"])

        item = app.FIRMWARE[0]
        trusted = app.verify_image(item).data
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root / "cache" / "images"
            cache.mkdir(parents=True, mode=0o700)
            candidate = cache / item["filename"]
            candidate.write_bytes(trusted)
            with patch.object(app, "HERE", root), patch.object(app, "IMAGE_CACHE", cache):
                image = app.verify_image(item)
                attacker = cache / "attacker.img"
                attacker.write_bytes(b"attacker-controlled replacement")
                attacker.replace(candidate)
                status = []
                worker = app.InstallWorker("192.0.2.1", image, "sample-password", "")
                worker.done.connect(lambda ok, msg: status.append((ok, msg)))
                worker.run()
        assert status and status[0][0]
        _, firmware_data, expected_sha256 = seen[-1]
        assert firmware_data == trusted
        assert hashlib.sha256(firmware_data).hexdigest() == expected_sha256 == item["sha256"]
        print("PASS cache replacement cannot change GUI snapshot")
    finally:
        app.engine.main = original


if __name__ == "__main__":
    main()
