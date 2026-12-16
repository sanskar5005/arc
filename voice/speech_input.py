"""Speech input: mic se sunta hai aur text banata hai (Hinglish, en-IN)."""

import time

import numpy as np
import sounddevice as sd
import speech_recognition as sr

SAMPLE_RATE = 16000
BLOCK_SECONDS = 0.03
BLOCK_SIZE = int(SAMPLE_RATE * BLOCK_SECONDS)
CALIBRATION_SECONDS = 0.5
SILENCE_SECONDS = 1.2
PRE_ROLL_BLOCKS = 10
RECOGNITION_LANGUAGE = "en-IN"


def _rms(block: np.ndarray) -> float:
    return float(np.sqrt(np.mean(block.astype(np.float32) ** 2)))


class SpeechInput:
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.recognizer = sr.Recognizer()

    def _log(self, message: str) -> None:
        try:
            import os
            os.makedirs(r"C:\ARC\logs", exist_ok=True)
            with open(r"C:\ARC\logs\mic.log", "a", encoding="utf-8") as f:
                f.write(time.strftime("%H:%M:%S") + "\t" + message + "\n")
        except Exception:
            pass
        if self.verbose:
            print(f"[mic: {message}]")

    def _record(self, wait_seconds: float, max_seconds: float):
        silence_limit = int(SILENCE_SECONDS / BLOCK_SECONDS)
        with sd.InputStream(
            samplerate=SAMPLE_RATE, channels=1, dtype="int16", blocksize=BLOCK_SIZE
        ) as stream:
            # Pehle aas-paas ka shor naapte hain
            levels = []
            for _ in range(int(CALIBRATION_SECONDS / BLOCK_SECONDS)):
                block, _ = stream.read(BLOCK_SIZE)
                levels.append(_rms(block))
            threshold = max(float(np.mean(levels)) * 3, 400.0)
            self._log(f"sun raha hoon... noise={float(np.mean(levels)):.0f} threshold={threshold:.0f}")

            pre_roll = []
            frames = []
            started = False
            silent_blocks = 0
            begin = time.time()
            peak = 0.0
            speech_begin = 0.0

            while True:
                block, _ = stream.read(BLOCK_SIZE)
                level = _rms(block)
                peak = max(peak, level)

                if not started:
                    pre_roll.append(block)
                    pre_roll = pre_roll[-PRE_ROLL_BLOCKS:]
                    if level > threshold:
                        started = True
                        speech_begin = time.time()
                        frames = list(pre_roll)
                    elif time.time() - begin > wait_seconds:
                        self._log(f"wait khatam, max level {peak:.0f}")
                        return None
                else:
                    frames.append(block)
                    silent_blocks = silent_blocks + 1 if level < threshold else 0
                    if silent_blocks >= silence_limit:
                        break
                    if time.time() - speech_begin > max_seconds:
                        break

        return np.concatenate(frames)

    def listen(self, wait_seconds: float = 8.0, max_seconds: float = 15.0) -> str:
        """Ek baar sunta hai. Kuch na bola ya samajh na aaya to khali string deta hai."""
        try:
            audio = self._record(wait_seconds, max_seconds)
        except Exception as error:
            self._log(f"mic error: {type(error).__name__}: {error}")
            return ""

        if audio is None:
            self._log("kuch sunai nahi diya")
            return ""

        data = sr.AudioData(audio.tobytes(), SAMPLE_RATE, 2)
        try:
            return self.recognizer.recognize_google(data, language=RECOGNITION_LANGUAGE).strip()
        except sr.UnknownValueError:
            self._log("samajh nahi aaya")
        except sr.RequestError as error:
            self._log(f"internet ya service error: {error}")
        return ""
