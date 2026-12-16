"""Command engine: text se open/close/folder jaise commands pakadta hai."""

import difflib
import re

from commands import quick_answers, system_control

from commands.app_control import (
    APPS,
    FOLDERS,
    PROCESSES,
    WEBSITES,
    close_target,
    open_folder,
    open_target,
)

VERBS = re.compile(r"\b(open|launch|start|kholo|khol|chalao|chala do|chalu karo)\b")
CLOSE_VERBS = re.compile(r"\b(close|clothes|clothe|cloths|cloze|exit|quit|band kar do|band kar de|band kar|band karo)\b")
ALL_NAMES = sorted(list(APPS) + list(WEBSITES), key=len, reverse=True)
CLOSE_NAMES = sorted(PROCESSES, key=len, reverse=True)
FOLDER_NAMES = [name for name in FOLDERS if name != "arc"]


class CommandEngine:
    def try_handle(self, text: str):
        """Command mila to result message deta hai, warna None (tab AI jawab dega)."""
        cleaned = text.lower().strip(" .!?,")

        system = system_control.handle(text)
        if system is not None:
            return system

        quick = quick_answers.handle(text)
        if quick is not None:
            return quick

        # Sirf approved naam bola ho (jaise "notepad") to seedha khol do
        if cleaned in ALL_NAMES:
            return open_target(cleaned)
        if cleaned in FOLDER_NAMES:
            return open_folder(cleaned)

        # Band karne wale commands (jaise "close notepad", "notepad band karo")
        if CLOSE_VERBS.search(cleaned):
            for name in CLOSE_NAMES:
                if re.search(rf"\b{re.escape(name)}\b", cleaned):
                    return close_target(name)
            return None

        if not VERBS.search(cleaned):
            return None

        # Folder commands (jaise "downloads kholo", "open documents folder")
        if re.search(r"\barc folder\b", cleaned):
            return open_folder("arc")
        for name in FOLDER_NAMES:
            stem = name.rstrip("s")
            if re.search(rf"\b{re.escape(stem)}s?\b", cleaned):
                return open_folder(name)

        for name in ALL_NAMES:
            if re.search(rf"\b{re.escape(name)}\b", cleaned):
                return open_target(name)

        name = self._extract_name(cleaned)
        if name:
            close = difflib.get_close_matches(name, ALL_NAMES, n=1, cutoff=0.75)
            return open_target(close[0] if close else name)

        return None

    @staticmethod
    def _extract_name(cleaned: str):
        match = re.match(r"^(?:open|launch)\s+(.+)$", cleaned) or re.match(
            r"^(.+?)\s+(?:kholo|khol do|khol de|chalao|chala do)$", cleaned
        )
        if match and len(match.group(1).split()) <= 3:
            return match.group(1)
        return None
