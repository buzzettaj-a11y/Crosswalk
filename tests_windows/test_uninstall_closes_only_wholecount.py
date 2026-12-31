"""A-17: uninstalling asks Wholecount to close (the uninstaller's InitializeUninstall, M15) and leaves an unrelated process
running. The uninstaller relaunches itself from a temporary copy, so the test waits for the app rather than for a fixed
time, and shows the uninstall log when the app is still open."""
import os
import subprocess
import sys
import time

import pytest

from conftest import installer

pytestmark = [pytest.mark.windows, pytest.mark.skipif(sys.platform != "win32", reason="Windows only")]


def test_uninstall_leaves_an_unrelated_process(tmp_path):
    setup = installer()
    target = tmp_path / "Wholecount"
    subprocess.run([str(setup), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", f"/DIR={target}"], check=True, timeout=600)
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
    # Start it as a person would. tests/conftest.py, imported by the firewall test's helper, sets QT_QPA_PLATFORM=offscreen
    # for this process, and an inherited offscreen platform gives the app no real window to ask to close.
    env = {k: v for k, v in os.environ.items() if k != "QT_QPA_PLATFORM"}
    app = subprocess.Popen([str(target / "Wholecount.exe")], env=env)
    try:
        # Wait for the window, the way a person has the app open: the uninstaller asks a window to close.
        from _ps import ps
        deadline = time.monotonic() + 60
        seen = ""
        while time.monotonic() < deadline and app.poll() is None:
            _, seen, _ = ps(f"(Get-Process -Id {app.pid}).MainWindowTitle")
            if seen == "Wholecount":
                break
            time.sleep(1)
        log = tmp_path / "uninstall.log"
        subprocess.run([str(target / "unins000.exe"), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", f"/LOG={log}"],
                       check=True, timeout=600)
        deadline = time.monotonic() + 30
        while app.poll() is None and time.monotonic() < deadline:
            time.sleep(0.5)
        text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else "(no uninstall log)"
        assert app.poll() is not None, f"Wholecount is still open. Its window title before uninstall: {seen!r}\nUninstall log:\n{text}"
        assert "Uninstall: Wholecount closed" in text, text
        assert other.poll() is None
    finally:
        other.terminate()
        if app.poll() is None:
            app.terminate()
