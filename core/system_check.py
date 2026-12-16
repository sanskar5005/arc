import json
import socket
import urllib.request

MODEL = "qwen2.5:7b"


def _get(path):
    with urllib.request.urlopen("http://127.0.0.1:11434" + path, timeout=3) as r:
        return json.loads(r.read().decode("utf-8"))


def check_ollama():
    try:
        _get("/api/tags")
        return True
    except Exception:
        return False


def check_model():
    try:
        names = [m.get("name", "") for m in _get("/api/ps").get("models", [])]
        return any(n.startswith(MODEL) for n in names)
    except Exception:
        return False


def check_mic():
    try:
        import sounddevice as sd
        return any(d.get("max_input_channels", 0) > 0 for d in sd.query_devices())
    except Exception:
        return False


def check_internet():
    try:
        socket.create_connection(("1.1.1.1", 53), timeout=3).close()
        return True
    except Exception:
        return False


def run_checks():
    return {
        "Ollama": check_ollama(),
        "AI model": check_model(),
        "Microphone": check_mic(),
        "Internet": check_internet(),
    }


def summary(results=None):
    r = results or run_checks()
    bad = [k for k, v in r.items() if not v]
    if not bad:
        return "Hello sir. All systems online."
    return "Hello sir. Issues found: " + ", ".join(bad) + "."


def _gpu_temp():
    try:
        import subprocess
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5,
        ).stdout.strip().splitlines()
        return int(out[0]) if out else None
    except Exception:
        return None


def stats_text():
    parts = []
    try:
        import psutil
        b = psutil.sensors_battery()
        if b is not None:
            state = "charging" if b.power_plugged else "on battery"
            parts.append("Battery %d percent, %s" % (b.percent, state))
        parts.append("RAM %d percent used" % psutil.virtual_memory().percent)
        free = psutil.disk_usage("C:\\").free // (1024 ** 3)
        parts.append("disk %d GB free" % free)
    except Exception:
        pass
    t = _gpu_temp()
    if t is not None:
        parts.append("GPU %d degrees" % t)
    return (", ".join(parts) + ".") if parts else ""


def full_report():
    r = run_checks()
    return (summary(r) + " " + stats_text()).strip()


if __name__ == "__main__":
    print(full_report())
