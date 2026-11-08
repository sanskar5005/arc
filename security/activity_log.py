"""Activity log: A.R.C. ke commands ka local record (logs/activity.log)."""

import os
from datetime import datetime

LOG_PATH = r"C:\ARC\logs\activity.log"
MAX_LEN = 500


def _clip(text):
    text = " ".join(str(text).split())
    return text if len(text) <= MAX_LEN else text[:MAX_LEN] + "..."


def log(kind, text, result=""):
    """Ek line likhta hai. Kabhi error nahi uthata, taaki A.R.C. na ruke."""
    try:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        line = "\t".join(
            [datetime.now().isoformat(timespec="seconds"), kind, _clip(text), _clip(result)]
        )
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def tail(n=5):
    try:
        with open(LOG_PATH, encoding="utf-8") as f:
            return f.read().splitlines()[-n:]
    except Exception:
        return []
