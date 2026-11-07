import sys

import numpy as np
import sounddevice as sd
import speech_recognition as sr

sys.stdout.reconfigure(encoding="utf-8")

SAMPLE_RATE = 16000
SECONDS = 5

print("Bolo... (5 sec)")
audio = sd.rec(int(SECONDS * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype="int16")
sd.wait()
print("Recording khatam.")

print("Awaaz level (max):", int(np.abs(audio).max()))

data = sr.AudioData(audio.tobytes(), SAMPLE_RATE, 2)
recognizer = sr.Recognizer()

for lang in ("hi-IN", "en-IN"):
    try:
        print(lang, "->", recognizer.recognize_google(data, language=lang))
    except sr.UnknownValueError:
        print(lang, "-> samajh nahi aaya")
    except sr.RequestError as error:
        print(lang, "-> internet ya service error:", error)
