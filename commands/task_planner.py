"""Task planner: plan to <goal> -> steps banata hai, confirmation ke baad chalata hai (sirf approved commands)."""

import json
import re

import ollama

from commands.memory_commands import CONFIRM_WORDS, CANCEL_WORDS

MODEL = "qwen2.5:7b"
MAX_STEPS = 6

PLAN = re.compile(r"^(?:make a plan to|plan to|plan for|plan:)\s*(.+)$", re.I)
BLOCKED = ("forget", "bhool", "delete", "uninstall", "install", "emergency", "shutdown")

PROMPT = (
    "You are a planner for a voice assistant. Break the user's goal into 1 to 6 steps. "
    "Each step MUST use one of these exact command styles: "
    "'open <app name>', 'close <app name>', 'open downloads', 'open documents', 'open desktop', "
    "'web search <question>', 'remind me in <N> minutes to <task>', 'remember <note>', "
    "'take a screenshot', 'volume up', 'volume down'. "
    "Return ONLY JSON like {\"steps\": [\"open notepad\"]}. "
    "If the goal cannot be done with these commands, return {\"steps\": []}."
)


def make_plan(goal):
    try:
        resp = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": goal},
            ],
            format="json",
            keep_alive="5m",
            options={"temperature": 0},
        )
        steps = json.loads(resp["message"]["content"]).get("steps", [])
    except Exception:
        return []
    clean = []
    for step in steps:
        if isinstance(step, str):
            step = step.strip()
            if step and not any(word in step.lower() for word in BLOCKED):
                clean.append(step)
    return clean[:MAX_STEPS]


class TaskPlanner:
    def __init__(self, handlers):
        self.handlers = handlers  # planner ke andar chalne wale handlers (planner khud nahi)
        self.pending = None

    def try_handle(self, text: str):
        cleaned = text.strip(" .!?,")
        lowered = cleaned.lower()

        if self.pending is not None:
            steps = self.pending
            self.pending = None
            if lowered in CONFIRM_WORDS:
                return self._run(steps)
            if lowered in CANCEL_WORDS:
                return "Alright, the plan was cancelled."

        match = PLAN.match(cleaned)
        if not match:
            return None
        steps = make_plan(match.group(1))
        if not steps:
            return "I could not make a safe plan for that."
        self.pending = steps
        listing = " ".join(f"{i}. {s}." for i, s in enumerate(steps, 1))
        return f"Plan: {listing} Say yes to run it."

    def _run(self, steps):
        results = []
        for i, step in enumerate(steps, 1):
            done = None
            for handler in self.handlers:
                done = handler.try_handle(step)
                if done:
                    break
            results.append(f"{i}: {done}" if done else f"{i}: skipped")
        return " | ".join(results)
