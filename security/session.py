"""Login session: sahi passphrase ke baad kuch ghante tak dobara nahi poochta."""

import hashlib
import hmac
import json
import os
import time

import psutil

from security import auth

SESSION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "session.json")
SESSION_HOURS = 12


def _sign(stamp: int, boot: int) -> str:
    with open(auth.AUTH_FILE, "r", encoding="utf-8") as file:
        key = bytes.fromhex(json.load(file)["hash"])
    return hmac.new(key, f"{stamp}|{boot}".encode("utf-8"), hashlib.sha256).hexdigest()


def start() -> None:
    """Login yaad rakho (passphrase sahi hone ke baad bulao)."""
    if not auth.is_set():
        return
    stamp = int(time.time())
    boot = int(psutil.boot_time())
    data = {"t": stamp, "boot": boot, "mac": _sign(stamp, boot)}
    with open(SESSION_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file)


def active() -> bool:
    """True agar pichla login abhi valid hai (time, restart, signature check)."""
    try:
        if not auth.is_set() or not os.path.exists(SESSION_FILE):
            return False
        with open(SESSION_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not hmac.compare_digest(_sign(data["t"], data["boot"]), data["mac"]):
            return False
        age = time.time() - data["t"]
        if age < 0 or age > SESSION_HOURS * 3600:
            return False
        if abs(int(psutil.boot_time()) - data["boot"]) > 10:
            return False
        return True
    except Exception:
        return False


def clear() -> None:
    """Login bhool jao (agli baar passphrase poochega)."""
    try:
        os.remove(SESSION_FILE)
    except FileNotFoundError:
        pass