"""Authentication: passphrase hash ke roop mein save hoti hai, seedha kabhi nahi."""

import getpass
import hashlib
import json
import os
import secrets

AUTH_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "auth.json")
ITERATIONS = 200_000


def _hash(passphrase: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), salt, ITERATIONS)


def is_set() -> bool:
    return os.path.exists(AUTH_FILE)


def set_passphrase(passphrase: str) -> None:
    salt = secrets.token_bytes(16)
    data = {"salt": salt.hex(), "hash": _hash(passphrase, salt).hex()}
    with open(AUTH_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file)


def verify(passphrase: str) -> bool:
    if not is_set():
        return True
    with open(AUTH_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)
    salt = bytes.fromhex(data["salt"])
    return secrets.compare_digest(_hash(passphrase, salt).hex(), data["hash"])


def setup() -> bool:
    """Nayi passphrase set karta hai (typing screen par nahi dikhti)."""
    first = getpass.getpass("Nayi passphrase likho (screen par nahi dikhegi): ")
    again = getpass.getpass("Dobara likho: ")
    if not first or first != again:
        print("Dono passphrase match nahi hui ya khali hai. Dobara try karo.")
        return False
    set_passphrase(first)
    print("Passphrase set ho gayi.")
    return True
