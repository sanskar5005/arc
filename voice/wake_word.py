"""Wake word: offline vosk se 'ARC' ka wait karta hai."""

import json
import time

import sounddevice as sd
from vosk import KaldiRecognizer, Model, SetLogLevel

from config import settings

MODEL_PATH = settings.BASE_DIR / "models" / "vosk-model-small-en-in-0.4"
SAMPLE_RATE = 16000
BLOCK_SIZE = 2000
WAKE_WORDS = {"arc", "ark"}
GRAMMAR = json.dumps(["arc", "ark", "hey arc", "hey ark", "a r c", "[unk]"])


class WakeWord:
    def __init__(self, verbose: bool = True):
        SetLogLevel(-1)
        self.verbose = verbose
        self.model = Model(str(MODEL_PATH))

    @staticmethod
    def _heard_wake(text: str) -> bool:
        return any(word in WAKE_WORDS for word in text.split()) or "a r c" in text

    def wait(self, timeout: float | None = None) -> bool:
        """Wake word sunne tak wait karta hai. Sunte hi True, timeout par False."""
        recognizer = KaldiRecognizer(self.model, SAMPLE_RATE, GRAMMAR)
        begin = time.time()

        with sd.RawInputStream(
            samplerate=SAMPLE_RATE, blocksize=BLOCK_SIZE, dtype="int16", channels=1
        ) as stream:
            while True:
                if timeout is not None and time.time() - begin > timeout:
                    return False

                data, _ = stream.read(BLOCK_SIZE)

                if recognizer.AcceptWaveform(bytes(data)):
                    text = json.loads(recognizer.Result()).get("text", "")
                    if self.verbose and text and text != "[unk]":
                        print(f"[wake: suna -> {text}]")
                else:
                    text = json.loads(recognizer.PartialResult()).get("partial", "")

                if self._heard_wake(text):
                    return True
