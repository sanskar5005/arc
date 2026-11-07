"""App control: sirf tay list ke apps aur websites khol sakta hai (safe whitelist)."""

import os
import subprocess
import webbrowser

NO_WINDOW = subprocess.CREATE_NO_WINDOW

# ("exe", file) = seedha exe se khulta hai
# ("start", naam) = Start Menu mein dikhne wale exact naam se khulta hai
APPS = {
    "notepad": ("exe", "notepad.exe"),
    "calculator": ("exe", "calc.exe"),
    "calc": ("exe", "calc.exe"),
    "paint": ("exe", "mspaint.exe"),
    "file explorer": ("exe", "explorer.exe"),
    "explorer": ("exe", "explorer.exe"),
    "task manager": ("exe", "taskmgr.exe"),
    "word": ("start", "Word"),
    "excel": ("start", "Excel"),
    "powerpoint": ("start", "PowerPoint"),
    "chrome": ("start", "Google Chrome"),
    "brave": ("start", "Brave"),
    "edge": ("start", "Microsoft Edge"),
    "vs code": ("start", "Visual Studio Code"),
    "vscode": ("start", "Visual Studio Code"),
    "visual studio code": ("start", "Visual Studio Code"),
    "steam": ("start", "Steam"),
    "ollama": ("start", "Ollama"),
    "vlc": ("start", "VLC media player"),
    "whatsapp": ("start", "WhatsApp"),
    "telegram": ("start", "Telegram Desktop"),
}

# str = default browser mein khulta hai
# (browser, url) = us browser mein khulta hai
WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "gmail": "https://mail.google.com",
    "claude": "https://claude.ai",
    "chatgpt": "https://chatgpt.com",
    "brave youtube": ("brave", "https://www.youtube.com"),
    "chrome claude": ("chrome", "https://claude.ai"),
    "chrome chatgpt": ("chrome", "https://chatgpt.com"),
}


def _launch_start_app(display_name: str) -> None:
    """Start Menu se app ka AppID dhoondh kar kholta hai."""
    script = (
        "(Get-StartApps | Where-Object { $_.Name -eq '" + display_name + "' } "
        "| Select-Object -First 1).AppID"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", script],
        capture_output=True,
        text=True,
        timeout=20,
        creationflags=NO_WINDOW,
    )
    app_id = result.stdout.strip()
    if not app_id:
        raise OSError("App not found in Start Menu")
    os.startfile(f"shell:AppsFolder\\{app_id}")


def open_target(name: str) -> str:
    """Naam ke hisaab se app ya website kholta hai aur result message deta hai."""
    key = name.strip().lower()

    if key in APPS:
        kind, value = APPS[key]
        try:
            if kind == "exe":
                os.startfile(value)
            else:
                _launch_start_app(value)
            return f"Opened {key}."
        except (OSError, subprocess.SubprocessError) as error:
            return f"Could not open {key}: {error}"

    if key in WEBSITES:
        target = WEBSITES[key]
        if isinstance(target, tuple):
            browser, url = target
            try:
                subprocess.Popen(
                    ["cmd", "/c", "start", "", browser, url], creationflags=NO_WINDOW
                )
            except OSError as error:
                return f"Could not open {key}: {error}"
        else:
            webbrowser.open(target)
        return f"Opened {key}."

    return f"'{key}' is not on my approved list."


PROCESSES = {
    "notepad": "notepad.exe",
    "calculator": "CalculatorApp.exe",
    "calc": "CalculatorApp.exe",
    "paint": "mspaint.exe",
    "task manager": "Taskmgr.exe",
    "word": "WINWORD.EXE",
    "excel": "EXCEL.EXE",
    "powerpoint": "POWERPNT.EXE",
    "chrome": "chrome.exe",
    "brave": "brave.exe",
    "edge": "msedge.exe",
    "vs code": "Code.exe",
    "vscode": "Code.exe",
    "visual studio code": "Code.exe",
    "steam": "steam.exe",
    "ollama": "ollama app.exe",
    "vlc": "vlc.exe",
    "whatsapp": "WhatsApp.exe",
    "telegram": "Telegram.exe",
}


def close_target(name: str) -> str:
    """Naam ke hisaab se app band karta hai (normal close request, force nahi)."""
    key = name.strip().lower()

    if key not in PROCESSES:
        return f"'{key}' is not on my approved close list."

    result = subprocess.run(
        ["taskkill", "/IM", PROCESSES[key]],
        capture_output=True,
        text=True,
        creationflags=NO_WINDOW,
    )
    if result.returncode == 0:
        return f"Closed {key}."
    return f"{key} is not running or could not be closed."


HOME = os.path.expanduser("~")

FOLDERS = {
    "desktop": os.path.join(HOME, "OneDrive", "Desktop"),
    "documents": os.path.join(HOME, "OneDrive", "Documents"),
    "downloads": os.path.join(HOME, "Downloads"),
    "arc": r"C:\ARC",
}


def open_folder(name: str) -> str:
    """Approved folder File Explorer mein kholta hai."""
    key = name.strip().lower()

    if key not in FOLDERS:
        return f"'{key}' folder is not on my approved list."

    path = FOLDERS[key]
    if not os.path.isdir(path):
        return f"{key} folder not found: {path}"

    try:
        os.startfile(path)
        return f"Opened {key} folder."
    except OSError as error:
        return f"Could not open {key} folder: {error}"
