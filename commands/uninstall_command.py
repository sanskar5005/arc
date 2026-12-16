import os
import subprocess
from pathlib import Path

PY = Path(r"C:\ARC\venv\Scripts\python.exe")
SCRIPT = Path(r"C:\ARC\security\uninstall.py")
TRIGGERS = ("uninstall arc", "uninstall a.r.c")


class UninstallCommand:
    def __init__(self, flag="--run"):
        self.flag = flag

    def try_handle(self, text):
        t = text.lower().strip(" .!?,")
        if t not in TRIGGERS:
            return None
        subprocess.Popen(
            [str(PY), str(SCRIPT), self.flag],
            cwd=os.environ.get("USERPROFILE", "C:\\"),
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )
        return "A secure uninstall window is open. Enter the passphrase there."
