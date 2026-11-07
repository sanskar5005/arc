"""Response Manager: user ke text ka jawab banata hai.

Abhi simple rules use hote hain. Phase 5 mein yahan Ollama AI judega.
"""

from config import settings

EXIT_WORDS = {"exit", "quit", "bye", "shutdown", "band karo"}


class ResponseManager:
    def is_exit(self, text: str) -> bool:
        return text.strip().lower() in EXIT_WORDS

    def get_response(self, text: str) -> str:
        cleaned = text.strip().lower()

        if not cleaned:
            return "Kuch boliye, sir."

        if cleaned in {"hello", "hi", "hey", "namaste"}:
            return settings.SIGNATURE_RESPONSE

        if "tumhara naam" in cleaned or "your name" in cleaned or "who are you" in cleaned:
            return f"Main {settings.ARC_NAME} hoon, {settings.ARC_FULL_NAME}. Aapka personal AI assistant."

        return f"{settings.SIGNATURE_RESPONSE} Aapne kaha: {text.strip()}"

