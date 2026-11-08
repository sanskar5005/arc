"""Reminders/timers: remind me in 10 minutes to X / set timer for 5 minutes (A.R.C. chalte rehne tak)."""

import re
import threading

UNIT = r"(seconds?|secs?|minutes?|mins?|hours?|hrs?)"
REMIND = re.compile(rf"^remind me in (\d+)\s*{UNIT}\s*(?:to |that )?(.*)$", re.I)
TIMER = re.compile(rf"^(?:set (?:a )?|start (?:a )?)?timer (?:for )?(\d+)\s*{UNIT}$", re.I)
SECONDS = {"s": 1, "m": 60, "h": 3600}
MAX_SECONDS = 24 * 3600


class Reminders:
    def __init__(self, notify=None):
        self.notify = notify or print
        self.timers = []

    def try_handle(self, text: str):
        cleaned = text.strip(" .!?,")
        match = REMIND.match(cleaned)
        label = ""
        if match:
            label = match.group(3).strip()
        else:
            match = TIMER.match(cleaned)
        if not match:
            return None
        amount = int(match.group(1))
        unit = match.group(2).lower()
        seconds = amount * SECONDS[unit[0]]
        if seconds <= 0 or seconds > MAX_SECONDS:
            return "I can set reminders from 1 second up to 24 hours."
        timer = threading.Timer(seconds, self._fire, args=(label,))
        timer.daemon = True
        timer.start()
        self.timers.append(timer)
        suffix = f" to {label}" if label else ""
        return f"Okay, I will remind you in {amount} {unit}{suffix}."

    def _fire(self, label):
        self.notify(f"Reminder: {label}." if label else "Your timer is up.")
