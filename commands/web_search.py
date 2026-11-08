"""Web search: web search / google / search online <sawaal> -> internet se chhota jawab + source."""

import re
from urllib.parse import urlparse

import ollama

MODEL = "qwen2.5:7b"

TRIGGER = re.compile(
    r"^(?:web search|search the web for|search the web|search online for|search online|google|internet pe dhundo|internet par dhundo)\s*(?:for\s+)?(.+)$",
    re.I,
)

PROMPT = (
    "Answer the question using ONLY the web search results given. "
    "Reply in at most two short sentences in plain English, no lists, no links. "
    "If the results do not answer it, say so honestly in one sentence."
)


def search(query, n=4):
    from ddgs import DDGS
    return DDGS().text(query, max_results=n)


class WebSearch:
    def try_handle(self, text: str):
        cleaned = text.strip(" .!?,")
        match = TRIGGER.match(cleaned)
        if not match:
            return None
        query = match.group(1).strip()
        try:
            results = search(query)
        except Exception:
            return "I could not reach the internet right now."
        if not results:
            return "I found nothing for that."
        context = "\n".join(f"- {r.get('title', '')}: {r.get('body', '')}" for r in results)
        try:
            resp = ollama.chat(
                model=MODEL,
                messages=[
                    {"role": "system", "content": PROMPT},
                    {"role": "user", "content": f"Question: {query}\n\nSearch results:\n{context}"},
                ],
                keep_alive="5m",
                options={"temperature": 0},
            )
            answer = resp["message"]["content"].strip()
        except Exception:
            return "I found results but could not summarise them."
        domain = urlparse(results[0].get("href", "")).netloc.replace("www.", "")
        return f"{answer} Source: {domain}." if domain else answer
