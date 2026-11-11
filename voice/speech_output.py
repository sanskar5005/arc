"""Speech output: pehle online (edge-tts), fail ho to offline (pyttsx3)."""

import asyncio
import os
import tempfile

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import edge_tts
import pygame
import pyttsx3

ONLINE_VOICE = "en-IN-PrabhatNeural"
ONLINE_RATE = "+25%"
ONLINE_PITCH = "-8Hz"
ONLINE_TIMEOUT = 20
OFFLINE_RATE = 185


class SpeechOutput:
    def __init__(self, verbose: bool = True):
        self.verbose = verbose

    def speak(self, text: str) -> None:
        text = text.strip()
        if not text:
            return

        try:
            self._speak_online(text)
            self._log("online")
        except Exception as error:
            self._log(f"offline ({type(error).__name__})")
            self._speak_offline(text)

    def _log(self, mode: str) -> None:
        try:
            import time
            os.makedirs(r"C:\ARC\logs", exist_ok=True)
            with open(r"C:\ARC\logs\voice.log", "a", encoding="utf-8") as f:
                f.write(time.strftime("%H:%M:%S ") + mode + "\n")
        except Exception:
            pass
        if self.verbose:
            print(f"[voice: {mode}]")

    def _speak_online(self, text: str) -> None:
        path = None
        try:
            fd, path = tempfile.mkstemp(suffix=".mp3")
            os.close(fd)
            import time; t0 = time.time(); asyncio.run(asyncio.wait_for(self._save(text, path), timeout=ONLINE_TIMEOUT)); self._log(f"audio bana: {time.time() - t0:.1f}s")
            t1 = time.time(); self._play(path); self._log(f"bajne mein: {time.time() - t1:.1f}s")
        finally:
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass

    async def _save(self, text: str, path: str) -> None:
        communicate = edge_tts.Communicate(
            text, ONLINE_VOICE, rate=ONLINE_RATE, pitch=ONLINE_PITCH
        )
        await communicate.save(path)

    def _play(self, path: str) -> None:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.wait(50)
        pygame.mixer.music.unload()

    def _speak_offline(self, text: str) -> None:
        engine = pyttsx3.init()
        for voice in engine.getProperty("voices"):
            if "david" in voice.name.lower():
                engine.setProperty("voice", voice.id)
                break
        engine.setProperty("rate", OFFLINE_RATE)
        engine.setProperty("volume", 1.0)
        engine.say(text)
        engine.runAndWait()




