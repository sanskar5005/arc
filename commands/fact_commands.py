"""Fact commands: what have you learned / forget fact <id> (confirmation ke saath)."""

import re

from memory import fact_store
from commands.memory_commands import CONFIRM_WORDS, CANCEL_WORDS

LIST_FACTS = re.compile(
    r"^(?:what have you learned(?: about me)?|what did you learn|show facts|list facts|kya seekha(?: hai)?)$",
    re.I,
)
FORGET_FACT = re.compile(r"^(?:forget fact|delete fact|bhool jao fact)\s+(\d+)$", re.I)


class FactCommands:
    def __init__(self):
        self.pending_delete = None

    def try_handle(self, text: str):
        cleaned = text.strip(" .!?,")
        lowered = cleaned.lower()

        if self.pending_delete is not None:
            fact_id = self.pending_delete
            self.pending_delete = None
            if lowered in CONFIRM_WORDS:
                if fact_store.delete_fact(fact_id):
                    return "Fact deleted."
                return "No fact with that number."
            if lowered in CANCEL_WORDS:
                return "Alright, the fact was not deleted."

        if LIST_FACTS.match(cleaned):
            rows = fact_store.list_facts()
            if not rows:
                return "I have not learned anything yet."
            return " | ".join(f"{fid}: {fact}" for fid, _, fact in rows[-5:])

        match = FORGET_FACT.match(cleaned)
        if match:
            self.pending_delete = int(match.group(1))
            return f"Delete fact number {self.pending_delete}? Say yes to confirm."

        return None
