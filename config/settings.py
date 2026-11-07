"""A.R.C. central settings. Baaki saare modules yahin se values padhenge."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# .env file ho to usse settings load hoti hain, warna neeche ke defaults use hote hain
load_dotenv(BASE_DIR / ".env")

ARC_NAME = "A.R.C."
ARC_FULL_NAME = "Adaptive Response Core"
SIGNATURE_RESPONSE = "Yes, sir."

USER_NAME = os.getenv("ARC_USER_NAME", "Sanskar")
LANGUAGE = os.getenv("ARC_LANGUAGE", "english")
LOG_LEVEL = os.getenv("ARC_LOG_LEVEL", "INFO")
OLLAMA_MODEL = os.getenv("ARC_MODEL", "qwen2.5:7b")

