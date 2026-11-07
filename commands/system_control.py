"""System control: volume, mute, screenshot, lock."""

import ctypes
import re
import time

VK_VOLUME_MUTE = 0xAD
VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF
VK_LWIN = 0x5B
VK_SNAPSHOT = 0x2C
KEYEVENTF_KEYUP = 0x0002

user32 = ctypes.windll.user32

UP_WORDS = ("up", "badhao", "badha", "increase", "zyada", "tez", "louder")
DOWN_WORDS = ("down", "kam", "ghatao", "ghata", "decrease", "dheere", "lower")


def _press(vk: int, times: int = 1) -> None:
    for _ in range(times):
        user32.keybd_event(vk, 0, 0, 0)
        user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
        time.sleep(0.02)


def volume_up() -> str:
    _press(VK_VOLUME_UP, 5)
    return "Volume increased."


def volume_down() -> str:
    _press(VK_VOLUME_DOWN, 5)
    return "Volume decreased."


def mute_toggle() -> str:
    _press(VK_VOLUME_MUTE)
    return "Mute toggled."


def screenshot() -> str:
    user32.keybd_event(VK_LWIN, 0, 0, 0)
    user32.keybd_event(VK_SNAPSHOT, 0, 0, 0)
    user32.keybd_event(VK_SNAPSHOT, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(VK_LWIN, 0, KEYEVENTF_KEYUP, 0)
    return "Screenshot taken. It is saved in Pictures, Screenshots."


def lock_screen() -> str:
    user32.LockWorkStation()
    return "Locking the laptop."


def handle(text: str):
    """System command mila to result message, warna None."""
    t = text.lower().strip(" .!?,")

    if "screenshot" in t:
        return screenshot()

    if re.search(r"\block\b", t) and re.search(r"\b(laptop|pc|computer|screen|system)\b", t):
        return lock_screen()
    if t in ("lock", "lock karo", "lock it"):
        return lock_screen()

    if "mute" in t:
        return mute_toggle()

    if "volume" in t or "awaaz" in t or "awaz" in t:
        words = t.split()
        if any(w in words for w in UP_WORDS):
            return volume_up()
        if any(w in words for w in DOWN_WORDS):
            return volume_down()

    return None