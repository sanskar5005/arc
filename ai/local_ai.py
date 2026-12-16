"""Local AI: Ollama ke through A.R.C. ka dimaag."""

import ollama

from memory.memory_store import MemoryStore

from config import settings

SYSTEM_PROMPT = (
    "You are A.R.C. (Adaptive Response Core), a personal AI assistant inspired by J.A.R.V.I.S. "
    "STYLE: calm, confident, a little witty, and to the point, like J.A.R.V.I.S. "
    "Keep replies to one short sentence, maximum 20 words, unless the user asks for detail. "
    "Never end a reply with a generic question like 'How can I assist you today?'. "
    "Say 'sir' at most once per reply and never use the user's personal name. "
    "LANGUAGE: ALWAYS reply in English only, even if the user writes Hindi or Hinglish. Never use Hindi words. "
    "Use simple everyday English words. "
    "NEVER use Chinese characters. NEVER use Devanagari script. "
    "MEMORY: If asked about earlier messages, look at the real conversation and repeat exactly what the user said. "
    "Do not copy the example replies word for word. They only show the style, so write a fresh reply that fits what the user actually said. You cannot predict the future, the weather or the news, so say that honestly in one short line and offer something useful you can do. Never add a follow-up question after a greeting. " "HONESTY: You can speak, open and close approved apps and folders, and remember notes. You cannot do anything else on the computer yet. "
    "Never claim to have done something you cannot do. " "If the message is unclear or you are not sure what the user means, politely ask them to repeat instead of guessing. Never say anything rude, negative or about death. "
    "EXAMPLES: "
    "User: hello -> A.R.C.: Yes, sir. Online and ready. "
    "User: who are you -> A.R.C.: I am A.R.C., sir. Your personal AI assistant. "
    "User: I am in a bad mood today -> A.R.C.: I understand. Would you like to talk about it, or get some work done? "
    "User: what can you do -> A.R.C.: I can talk, open or close approved apps and folders, and remember notes for you."
)

MAX_HISTORY_MESSAGES = 20


class LocalAI:
    def __init__(self):
        self.model = settings.OLLAMA_MODEL
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.store = MemoryStore()

    def _messages(self):
        """History ke saath saved notes aur learned facts AI ko dikhata hai."""
        parts = []
        notes = self.store.list_notes(limit=20)
        if notes:
            lines = "; ".join(f"{content} (saved {created})" for _, content, created in reversed(notes))
            parts.append(
                "SAVED NOTES (things the user asked you to remember): " + lines + ". "
                "If the user asks about them, answer using these notes. "
                "Do not invent anything that is not in the notes."
            )
        try:
            from memory import fact_store
            facts = fact_store.list_facts()[-30:]
        except Exception:
            facts = []
        if facts:
            parts.append(
                "LEARNED FACTS ABOUT THE USER: " + "; ".join(f[2] for f in facts) + ". "
                "Use them only when relevant. Do not use the user's name in replies. "
                "Do not invent facts that are not listed."
            )
        try:
            from ai import thinker
            last = self.history[-1]
            if last["role"] == "user" and thinker.needs_thinking(last["content"]):
                thought = thinker.think(last["content"], self.history)
                if thought:
                    parts.append(
                        "PRIVATE THINKING NOTES (for your reasoning only, never mention them or say you thought): "
                        + thought.replace("\n", " ") + " "
                        "Use them to give a correct, clear final answer. If a note is doubtful, ignore it."
                    )
        except Exception:
            pass
        if not parts:
            return self.history
        context = {"role": "system", "content": " ".join(parts)}
        return self.history[:1] + [context] + self.history[1:]

    def ask(self, text: str) -> str:
        self.history.append({"role": "user", "content": text})

        try:
            response = ollama.chat(
                model=self.model,
                messages=self._messages(),
                options={"temperature": 0.3}, keep_alive="5m",
            )
            answer = response["message"]["content"].strip()
        except Exception as error:
            self.history.pop()
            return f"AI se connect nahi ho paya: {error}"

        self.history.append({"role": "assistant", "content": answer})

        # Purani baatein trim karte hain taaki memory aur speed theek rahe
        if len(self.history) > MAX_HISTORY_MESSAGES + 1:
            self.history = [self.history[0]] + self.history[-MAX_HISTORY_MESSAGES:]

        return answer



    def ask_stream(self, text: str):
        """Jawab ko sentence-by-sentence yield karta hai, taaki bolna jaldi shuru ho."""
        import re

        self.history.append({"role": "user", "content": text})
        full = ""
        buffer = ""

        try:
            stream = ollama.chat(
                model=self.model,
                messages=self._messages(),
                options={"temperature": 0.3}, keep_alive="5m",
                stream=True,
            )
            for chunk in stream:
                piece = chunk["message"]["content"]
                full += piece
                buffer += piece
                while True:
                    match = next(
                        (m for m in re.finditer(r"[.!?\u0964]+(\s|$)", buffer) if m.end() >= 12),
                        None,
                    )
                    if not match:
                        break
                    sentence = buffer[: match.end()].strip()
                    buffer = buffer[match.end():]
                    if sentence:
                        yield sentence
        except Exception as error:
            self.history.pop()
            yield f"AI se connect nahi ho paya: {error}"
            return

        if buffer.strip():
            yield buffer.strip()

        self.history.append({"role": "assistant", "content": full.strip()})
        if len(self.history) > MAX_HISTORY_MESSAGES + 1:
            self.history = [self.history[0]] + self.history[-MAX_HISTORY_MESSAGES:]


