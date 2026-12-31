"""Run an isolated local demo, check available tools, or start the optional hub."""

import argparse
import asyncio
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def show(url, launch):
    print(url, flush=True)
    if launch:
        try:
            webbrowser.open(url)
        except (OSError, webbrowser.Error):
            print("Open the address above in your browser.")


def preview(launch, codex):
    sys.path.insert(0, str(ROOT / "clients/mobile"))
    from server import Agent, create

    with tempfile.TemporaryDirectory(prefix="scitaste-") as workspace:
        if codex:
            command = shutil.which("codex")
            if not command:
                raise SystemExit("Codex missing on PATH. Run without --codex for a local demo.")
            agent = Agent("codex", [command, "app-server"], workspace)
        else:
            agent = Agent("demo", [], workspace)
        with create(0, {agent.kind: agent}) as srv:
            url = f"http://127.0.0.1:{srv.server_port}/"
            try:
                if codex:
                    print("Uses Codex. Sending may incur charges. Press Ctrl+C to stop.")
                    print(
                        "Paste this private connection code in the browser:", srv.auth[7:].decode()
                    )
                else:
                    print("SciTaste local echo demo. No model calls. Press Ctrl+C to stop.")
                    url += "#demo=" + srv.auth[7:].decode()
                show(url, launch)
                srv.serve_forever()
            finally:
                try:
                    asyncio.run_coroutine_threadsafe(agent.close(), srv.loop).result(timeout=8)
                finally:
                    srv.loop.call_soon_threadsafe(srv.loop.stop)
                    srv.worker.join()
                    srv.loop.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument(
        "--codex", action="store_true", help="Use an existing Codex CLI in an empty workspace"
    )
    action.add_argument(
        "--check", action="store_true", help="Show local capabilities without launching tools"
    )
    action.add_argument(
        "--hub", action="store_true", help="Run the account and community preview on Linux or macOS"
    )
    action.add_argument(
        "--station",
        action="store_true",
        help="Run a Linux private workbench and confirm hub requests",
    )
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument(
        "--origin", default="http://127.0.0.1:18769", help="Hub address for --station"
    )
    args = parser.parse_args()
    if args.check:
        print(platform.system(), platform.machine(), "Python", platform.python_version())
        for tool in ("codex", "qwen", "node", "bwrap", "ssh"):
            print(tool, "on PATH" if shutil.which(tool) else "not on PATH")
        print("Local demo available. Login, billing and profiles are not checked.")
        return
    if not (args.hub or args.station):
        preview(not args.no_browser, args.codex)
        return
    os.umask(0o077)
    sys.path.insert(0, str(ROOT / "workspace/scripts"))
    if args.hub:
        if sys.platform not in ("linux", "darwin"):
            parser.error("Use a trusted hub URL or run --hub on Linux or macOS.")
        import service_hub

        with service_hub.server(18769) as hub:
            show(hub.origin, not args.no_browser)
            hub.serve_forever()
        return
    if not sys.platform.startswith("linux"):
        parser.error("This station adapter currently requires Linux.")
    import threading

    import station_link

    sys.path.insert(0, str(ROOT / "clients"))
    import workbench_server

    workbench_server.HOME.parent.mkdir(mode=0o700, exist_ok=True)
    link = Path.home() / ".local/bin/scitaste-workbench"
    installed = link.resolve() == Path(workbench_server.__file__).resolve()
    running = (
        installed
        and shutil.which("systemctl")
        and subprocess.run(
            ["systemctl", "--user", "is-active", "--quiet", "scitaste-workbench.service"]
        ).returncode
        == 0
    )

    def register(access):
        if access.mode() != "private":
            print("Private mode lets you approve each browser for history and chat.")
            if input("Enable private mode for this checkout? [y/N] ").strip().lower() != "y":
                return
            access.configure("private")
        station_link.run(args.origin, access)

    if running:
        from station_access import Access
        from station_cli import doctor

        access = Access(workbench_server.HOME)
        if not doctor(access)["webReachable"]:
            parser.error("Installed workbench unavailable. Run scitaste-workbench doctor.")
        print("Using the installed workbench from this folder.")
        register(access)
        return
    with workbench_server.server() as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            register(srv.app.access)
        finally:
            srv.shutdown()


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except OSError as exc:
        raise SystemExit(
            f"Cannot start SciTaste ({exc.strerror}). Check the port and folder permissions."
        ) from None
