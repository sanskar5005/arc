import json
import ollama
from memory import fact_store

MODEL = "qwen2.5:7b"

PROMPT = (
    "You extract long-term facts about the user from one message. "
    "Return ONLY JSON like {\"facts\": [\"...\"]}. "
    "Include only lasting personal facts (name, preferences, projects, skills, routine, goals). "
    "Skip questions, commands, small talk and temporary things. "
    "Write each fact as a short English sentence starting with 'User'. "
    "If there is nothing worth saving, return {\"facts\": []}."
)


def extract_facts(user_text):
    try:
        resp = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": user_text},
            ],
            format="json",
            keep_alive="5m",
            options={"temperature": 0},
        )
        data = json.loads(resp["message"]["content"])
        facts = data.get("facts", [])
    except Exception:
        return []
    return [f.strip() for f in facts if isinstance(f, str) and f.strip()]


def learn_from(user_text):
    saved = []
    for fact in extract_facts(user_text):
        if fact_store.add_fact(fact, "auto") is not None:
            saved.append(fact)
    return saved
