"""Exercise the GUI-to-engine handoff without touching a router."""

import app


def main():
    original = app.engine.main
    seen = []

    def fake_engine(args):
        seen.append(args)
        return 0

    app.engine.main = fake_engine
    try:
        for item in app.FIRMWARE:
            status = []
            worker = app.InstallWorker("192.0.2.1", item, "sample-password", "")
            worker.done.connect(lambda ok, msg: status.append((ok, msg)))
            worker.run()
            assert status and status[0][0]
            args = seen[-1]
            assert args[0] == "192.0.2.1"
            assert args[1].endswith(item["filename"])
            assert args[2:] == ["--slot", "auto", "--password", "sample-password"]
            assert worker.password == ""
            print("PASS GUI handoff", item["id"])
    finally:
        app.engine.main = original


if __name__ == "__main__":
    main()
