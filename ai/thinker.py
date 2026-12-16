"""Thinking layer: mushkil sawaalon par jawab se pehle private sochta hai."""

import re

import ollama

from config import settings

HARD_WORDS = (
    "why", "how", "explain", "compare", "difference", "plan", "solve",
    "calculate", "should", "better", "best", "pros", "cons", "debug",
    "code", "write", "teach", "reason", "improve", "fix",
)

THINK_PROMPT = (
    "You are the private reasoning engine of A.R.C. "
    "Think step by step about the user's question. "
    "Break it into small parts, check each part, and note any doubt or missing information. "
    "Write short numbered notes in plain English. "
    "Do NOT write the final answer here. Maximum 120 words. "
    "NEVER use Chinese characters or Devanagari script."
)


def needs_thinking(text: str) -> bool:
    """Chhote ya simple messages par soch nahi chalti, sirf mushkil sawaalon par."""
    words = re.findall(r"[a-zA-Z']+", text.lower())
    if len(words) < 4:
        return False
    if len(words) >= 7:
        return True
    return any(w in HARD_WORDS for w in words)


def think(text: str, history=None) -> str:
    """Private thinking notes return karta hai. Error aaye to khaali string."""
    recent = [m for m in (history or []) if m["role"] in ("user", "assistant")][-6:]
    if recent and recent[-1]["role"] == "user" and recent[-1]["content"] == text:
        recent = recent[:-1]
    messages = (
        [{"role": "system", "content": THINK_PROMPT}]
        + recent
        + [{"role": "user", "content": text}]
    )
    try:
        response = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=messages,
            options={"temperature": 0.2, "num_predict": 220},
            keep_alive="5m",
        )
        return response["message"]["content"].strip()
    except Exception:
        return ""


if __name__ == "__main__":
    import sys

    q = " ".join(sys.argv[1:]) or "why is the sky blue"
    print("needs_thinking:", needs_thinking(q))
    print("--- notes ---")
    print(think(q))