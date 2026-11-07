"""Memory commands: yaad rakho / kya yaad hai / dhundo / bhool jao (confirmation ke saath)."""

import re

from memory.memory_store import MemoryStore

REMEMBER = re.compile(
    r"^(?:yaad rakho|yaad rakh|remember|note karo|note kar)\s*(?:that\s+)?(.+)$", re.I
)
LIST_ALL = re.compile(
    r"^(?:kya yaad hai|meri notes|saari notes|sab yaad|what do you remember|show notes|list notes)$",
    re.I,
)
SEARCH = re.compile(r"^(?:dhundo|search|find note)\s+(.+)$", re.I)
FORGET = re.compile(r"^(?:bhool jao|forget)\s+(\d+)$", re.I)

CONFIRM_WORDS = {"haan", "han", "ha", "haa", "haan ji", "haanji", "ji haan", "yes", "yeah", "confirm", "pakka", "kar do"}
CANCEL_WORDS = {"nahi", "no", "cancel", "ruko", "mat hatao"}


class MemoryCommands:
    def __init__(self):
        self.store = MemoryStore()
        self.pending_delete = None  # note id jiski confirmation baaki hai

    def try_handle(self, text: str):
        """Memory command mila to result message deta hai, warna None."""
        cleaned = text.strip(" .!?,")
        lowered = cleaned.lower()

        # Delete ki confirmation baaki ho to pehle wo dekho
        if self.pending_delete is not None:
            note_id = self.pending_delete
            self.pending_delete = None
            if lowered in CONFIRM_WORDS:
                if self.store.delete_note(note_id):
                    return "Note deleted."
                return "No note with that number."
            if lowered in CANCEL_WORDS:
                return "Alright, the note was not deleted."
            # Koi aur baat boli ho to delete cancel, aur wo baat aam tarah chalegi

        match = REMEMBER.match(cleaned)
        if match:
            note_id = self.store.add_note(match.group(1))
            return f"Noted. Note number {note_id}."

        if LIST_ALL.match(cleaned):
            rows = self.store.list_notes(limit=5)
            if not rows:
                return "I have nothing saved yet."
            return self._format(rows)

        match = SEARCH.match(cleaned)
        if match:
            rows = self.store.search_notes(match.group(1))
            if not rows:
                return "Nothing found for that."
            return self._format(rows[:5])

        match = FORGET.match(cleaned)
        if match:
            self.pending_delete = int(match.group(1))
            return f"Delete note number {self.pending_delete}? Say yes to confirm."

        return None

    @staticmethod
    def _format(rows) -> str:
        return " | ".join(f"{note_id}: {content}" for note_id, content, _ in rows)
