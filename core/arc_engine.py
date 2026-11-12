"""A.R.C. Engine: main loop (text/voice input, wake mode, voice output)."""

import getpass

from ai.local_ai import LocalAI
from config import settings
from commands.command_engine import CommandEngine
from commands.memory_commands import MemoryCommands
from commands.fact_commands import FactCommands
from commands.web_search import WebSearch
from commands.reminders import Reminders
from commands.task_planner import TaskPlanner
from commands.uninstall_command import UninstallCommand
from security import activity_log
import threading
from ai.fact_extractor import learn_from
from security import auth, session
from security.emergency import EmergencyStop
from core.response_manager import ResponseManager
from voice.speech_input import SpeechInput
from voice.speech_output import SpeechOutput

SLEEP_WORDS = {"sleep", "so jao", "wake mode band"}


class ArcEngine:
    def __init__(self):
        self.responder = ResponseManager()
        self.ai = LocalAI()
        self.voice = SpeechOutput()
        self.mic = SpeechInput()
        self.commands = CommandEngine()
        self.memory_cmds = MemoryCommands()
        self.fact_cmds = FactCommands()
        self.web_cmds = WebSearch()
        self.reminders = Reminders(notify=self.say)
        self.handlers = [self.fact_cmds, self.memory_cmds, self.web_cmds, self.reminders, self.commands]
        self.planner = TaskPlanner(list(self.handlers))
        self.handlers.insert(0, self.planner)
        self.handlers.insert(1, UninstallCommand())
        self.emergency = EmergencyStop()
        self.wake = None  # wake mode pehli baar chalne par load hoga

    def say(self, text: str) -> None:
        print(f"ARC: {text}")
        self.voice.speak(text)

    def get_user_text(self):
        """Type kiya hua text deta hai. Sirf Enter dabane par mic se sunta hai."""
        try:
            typed = input("\nAap (Enter = bolo, 'wake' = wake mode, ya type karo): ")
        except (KeyboardInterrupt, EOFError):
            return None

        if typed.strip():
            return typed

        heard = self.mic.listen()
        if heard:
            print(f"Aap (voice): {heard}")
        return heard

    def process(self, text: str) -> bool:
        """True = A.R.C. chalta rahe, False = band ho jaye."""
        cleaned = text.strip(" .!?,")
        if not cleaned:
            return True

        if self.responder.is_exit(cleaned):
            activity_log.log("exit", cleaned)
            self.say("Shutting down. Goodbye, sir.")
            return False

        emergency = self.emergency.check(cleaned)
        if emergency:
            if self.emergency.active:
                self.memory_cmds.pending_delete = None
                self.fact_cmds.pending_delete = None
                self.planner.pending = None
            activity_log.log("emergency", cleaned, emergency)
            self.say(emergency)
            return True

        handled = None
        source = ""
        for handler in self.handlers:
            handled = handler.try_handle(cleaned)
            if handled:
                source = type(handler).__name__
                break
        if handled:
            activity_log.log("command:" + source, cleaned, handled)
            self.say(f"{settings.SIGNATURE_RESPONSE} {handled}")
            return True
        print("ARC: ...")
        reply = []
        for sentence in self.ai.ask_stream(cleaned):
            self.say(sentence)
            reply.append(sentence)
        activity_log.log("ai", cleaned, " ".join(reply))
        if len(cleaned.split()) >= 3:
            threading.Thread(target=learn_from, args=(cleaned,), daemon=True).start()
        return True

    def wake_mode(self) -> bool:
        """True = typing mode par wapas, False = A.R.C. band."""
        if self.wake is None:
            from voice.wake_word import WakeWord

            self.wake = WakeWord()

        print("[Wake mode on: 'Hey ARC' bolo. 'sleep' bolo ya Ctrl+C dabao wapas jaane ke liye]")
        try:
            while True:
                self.wake.wait()
                self.say(settings.SIGNATURE_RESPONSE)

                heard = self.mic.listen()
                if not heard:
                    continue
                print(f"Aap (voice): {heard}")

                if heard.strip(" .!?,").lower() in SLEEP_WORDS:
                    self.say("Wake mode off.")
                    return True

                if not self.process(heard):
                    return False
        except KeyboardInterrupt:
            print("\n[Wake mode band]")
            return True

    def authenticate(self) -> bool:
        """Start par passphrase poochta hai. 3 galat try ke baad band."""
        return True  # startup passphrase off (2.0), only uninstall needs it
        if not auth.is_set():
            return True
        if session.active():
            return True
        for attempt in range(3):
            try:
                entered = getpass.getpass("Passphrase: ")
            except (KeyboardInterrupt, EOFError):
                return False
            if auth.verify(entered):
                session.start()
                return True
            print(f"Wrong passphrase. {2 - attempt} tries left.")
        print("Access denied. A.R.C. is shutting down.")
        return False

    def run(self):
        print("=" * 40)
        print(f"{settings.ARC_NAME} - {settings.ARC_FULL_NAME}")
        print("Bolne ke liye Enter dabao. Band karne ke liye 'exit' likho ya bolo.")
        print("=" * 40)
        if not self.authenticate():
            return
        self.say(f"{settings.SIGNATURE_RESPONSE} I am online.")

        while True:
            user_text = self.get_user_text()

            if user_text is None:
                print("\nARC: Shutting down. Goodbye, sir.")
                break

            if user_text.strip().lower() == "wake":
                if not self.wake_mode():
                    break
                continue

            if not self.process(user_text):
                break


