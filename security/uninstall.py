import os
from pathlib import Path

ARC_DIR = Path(r"C:\ARC")


def _shortcut_dirs():
    home = Path(os.environ.get("USERPROFILE", ""))
    appdata = Path(os.environ.get("APPDATA", ""))
    return [
        home / "Desktop",
        home / "OneDrive" / "Desktop",
        appdata / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup",
        appdata / "Microsoft" / "Internet Explorer" / "Quick Launch" / "User Pinned" / "TaskBar",
    ]


def find_shortcuts():
    found = []
    for d in _shortcut_dirs():
        if d.is_dir():
            found.extend(sorted(d.glob("ARC*.lnk")))
    return found


def dry_run():
    shortcuts = find_shortcuts()
    files = 0
    size = 0
    if ARC_DIR.is_dir():
        for p in ARC_DIR.rglob("*"):
            try:
                if p.is_file():
                    files += 1
                    size += p.stat().st_size
            except OSError:
                pass
    lines = ["DRY RUN - kuch delete nahi hua.", "Delete hoga:"]
    lines.append(f"  Folder: {ARC_DIR} ({files} files, {size / 1024 / 1024:.1f} MB)")
    for s in shortcuts:
        lines.append(f"  Shortcut: {s}")
    lines.append("Nahi hatega: Ollama, qwen2.5:7b model, Python.")
    return "\n".join(lines)


def check_confirmation(passphrase, typed_text):
    from security import auth
    if not auth.verify(passphrase):
        return False, "Passphrase galat hai."
    if typed_text.strip() != "DELETE ARC":
        return False, "Confirmation text galat hai."
    return True, "OK"

def build_delete_command():
    parts = ["ping 127.0.0.1 -n 6 >nul"]
    for s in find_shortcuts():
        parts.append(f'del /f /q "{s}"')
    parts.append(f'rmdir /s /q "{ARC_DIR}"')
    return " & ".join(parts)


def execute(dry=True):
    import subprocess
    cmd = build_delete_command()
    if dry:
        return "DRY: " + cmd
    subprocess.Popen(
        ["cmd", "/c", cmd],
        cwd=os.environ.get("USERPROFILE", "C:\\"),
        creationflags=0x00000008 | 0x00000200,
        close_fds=True,
    )
    return "Uninstall shuru. A.R.C. band hone ke baad files delete hongi."

def _arc_running():
    try:
        import psutil
    except ImportError:
        return []
    me = psutil.Process()
    skip = {me.pid}
    try:
        for par in me.parents():
            skip.add(par.pid)
    except Exception:
        pass
    for ch in me.children(recursive=True):
        skip.add(ch.pid)
    found = []
    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if p.info["pid"] in skip:
                continue
            cmdline = " ".join(p.info["cmdline"] or []).lower()
            name = (p.info["name"] or "").lower()
            if "c:\\arc" in cmdline and "python" in name:
                found.append(p.info["pid"])
        except Exception:
            pass
    return found


def _stop_arc(pids):
    import time
    import psutil
    for pid in pids:
        try:
            psutil.Process(pid).terminate()
        except Exception:
            pass
    time.sleep(3)
    for pid in pids:
        try:
            p = psutil.Process(pid)
            if p.is_running():
                p.kill()
        except Exception:
            pass


def run_cli(real=False):
    import getpass
    import sys
    sys.path.insert(0, str(ARC_DIR))
    from security import auth

    print(dry_run())
    print()
    verified = False
    for _ in range(3):
        if auth.verify(getpass.getpass("Passphrase: ")):
            verified = True
            break
        print("Passphrase galat hai.")
    if not verified:
        print("3 galat try. Uninstall cancel.")
        return
    typed = input("Confirm karne ke liye DELETE ARC type karo: ")
    if typed.strip() != "DELETE ARC":
        print("Text match nahi hua. Uninstall cancel.")
        return
    running = _arc_running()
    if real:
        if running:
            print("A.R.C. band kar raha hoon...")
            _stop_arc(running)
    elif running:
        print("TEST MODE: A.R.C. chal raha hai (PID: " + ", ".join(str(i) for i in running) + "), band nahi kiya.")
    print(execute(dry=not real))


if __name__ == "__main__":
    import sys
    if "--run" in sys.argv:
        run_cli(real=True)
    elif "--test" in sys.argv:
        run_cli(real=False)
    else:
        print(dry_run())
