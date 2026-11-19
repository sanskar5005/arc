"""A.R.C. dashboard: orb on the left, chat panel on the right (PySide6)."""

import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from config import settings
from core.arc_engine import ArcEngine
from interface.lock_screen import ask_passphrase
from interface.orb import ArcOrb
# from interface.stats_panel import StatsPanel

STYLE = """
QMainWindow, QWidget { background-color: #050b14; color: #d6f6ff; font-family: Consolas, monospace; font-size: 14px; }
QLabel#title { color: #00e5ff; font-size: 30px; font-weight: bold; letter-spacing: 8px; }
QLabel#subtitle { color: #4a7a8c; font-size: 11px; letter-spacing: 4px; }
QTextEdit { background-color: #07131f; border: 1px solid #0b4a5c; border-radius: 6px; padding: 8px; }
QLineEdit { background-color: #07131f; border: 1px solid #00e5ff; border-radius: 6px; padding: 8px; color: #ffffff; }
QLineEdit:disabled { border: 1px solid #1c3a46; color: #4a7a8c; }
QPushButton { background-color: #07131f; border: 1px solid #00e5ff; border-radius: 6px; padding: 8px 18px; color: #00e5ff; font-weight: bold; }
QPushButton:hover { background-color: #0b2a38; }
QPushButton:disabled { border: 1px solid #1c3a46; color: #4a7a8c; }
QPushButton#emergency { border: 1px solid #ff3d3d; color: #ff3d3d; }
QPushButton#emergency:hover { background-color: #2a0b0b; }
QCheckBox { color: #4a7a8c; }
"""


class Worker(QThread):
    """Engine ka kaam alag thread mein, taaki window freeze na ho."""

    reply = Signal(str)
    speaking = Signal(bool)

    def __init__(self, engine, text, speak):
        super().__init__()
        self.engine = engine
        self.text = text
        self.speak = speak
        self.keep_running = True

    def run(self):
        def gui_say(message):
            self.reply.emit(message)
            if self.speak:
                self.speaking.emit(True)
                try:
                    self.engine.voice.speak(message)
                except Exception as error:
                    self.reply.emit(f"[voice error: {error}]")
                finally:
                    self.speaking.emit(False)

        original_say = self.engine.say
        self.engine.say = gui_say
        try:
            self.keep_running = self.engine.process(self.text)
        except Exception as error:
            self.reply.emit(f"Error: {error}")
        finally:
            self.engine.say = original_say


def _glog(msg):
    try:
        import os
        import time
        os.makedirs(r"C:\ARC\logs", exist_ok=True)
        with open(r"C:\ARC\logs\warmup.log", "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + msg + "\n")
    except Exception:
        pass


class StartupGreeter(QThread):
    """Startup par system check karke greeting deta hai."""

    reply = Signal(str)
    speaking = Signal(bool)

    def __init__(self, engine, speak):
        super().__init__()
        self.engine = engine
        self.speak = speak

    def run(self):
        import time
        try:
            if r"C:\ARC" not in sys.path:
                sys.path.insert(0, r"C:\ARC")
            from core import system_check
            _glog('greeter start')
            for _ in range(20):
                if system_check.check_ollama() and system_check.check_model():
                    break
                time.sleep(3)
            _glog('model wait done')
            results = system_check.run_checks()
            message = (system_check.summary(results) + " " + system_check.stats_text()).strip()
            spoken = system_check.summary(results)
            _glog('report ready')
        except Exception as error:
            message = f"Hello sir. System check failed: {error}"
            spoken = message
        self.reply.emit(message)
        if self.speak:
            self.speaking.emit(True)
            try:
                _glog('speak start')
                self.engine.voice.speak(spoken)
                _glog('speak end')
            except Exception as e:
                _glog('speak error ' + repr(e))
            finally:
                self.speaking.emit(False)


class WakeListener(QThread):
    """Dashboard mein 'Hey ARC' sunta hai, phir command sunke bhejta hai."""
    heard = Signal(str)

    def __init__(self, engine, speak_enabled):
        super().__init__()
        self.engine = engine
        self.speak_enabled = speak_enabled
        self.paused = False
        self.stop_flag = False

    def _log(self, message):
        try:
            import time
            with open(r"C:\ARC\logs\wake.log", "a", encoding="utf-8") as f:
                f.write(time.strftime("%H:%M:%S") + "\t" + message + "\n")
        except Exception:
            pass

    def run(self):
        try:
            from voice.wake_word import WakeWord
            wake = WakeWord(verbose=False)
        except Exception as error:
            self._log("wake load error: " + str(error))
            return
        self._log("wake listener started")
        while not self.stop_flag:
            if self.paused:
                self.msleep(300)
                continue
            try:
                if not wake.wait(timeout=4.0):
                    continue
                self._log("wake heard")
                if self.speak_enabled():
                    self.engine.voice.speak("Yes, sir.")
                text = self.engine.mic.listen()
                self._log("command heard, chars: " + str(len(text or "")))
                if text and not self.paused:
                    self.heard.emit(text)
            except Exception as error:
                self._log("error: " + str(error))
                self.msleep(2000)


class ArcWindow(QMainWindow):
    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.worker = None
        self.setWindowTitle("A.R.C. - Adaptive Response Core")
        self.resize(1280, 720)

        self.orb = ArcOrb()
        # self.stats = StatsPanel()
        self.orb.zoom = 0.8

        title = QLabel("A.R.C.")
        title.setObjectName("title")
        subtitle = QLabel("ADAPTIVE RESPONSE CORE")
        subtitle.setObjectName("subtitle")
        self.status = QLabel()
        head_left = QVBoxLayout()
        head_left.addWidget(title)
        head_left.addWidget(subtitle)
        header = QHBoxLayout()
        header.addLayout(head_left)
        header.addStretch()
        header.addWidget(self.status)

        self.log = QTextEdit()
        self.log.setReadOnly(True)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type a command and press Enter...")
        self.input.returnPressed.connect(self.send)

        self.send_button = QPushButton("SEND")
        self.send_button.clicked.connect(self.send)
        self.emergency_button = QPushButton("EMERGENCY")
        self.emergency_button.setObjectName("emergency")
        self.emergency_button.clicked.connect(lambda: self.run_text("emergency stop"))
        self.voice_box = QCheckBox("Voice")
        self.voice_box.setChecked(True)

        buttons = QHBoxLayout()
        buttons.addWidget(self.send_button)
        buttons.addWidget(self.emergency_button)
        buttons.addStretch()
        buttons.addWidget(self.voice_box)

        right = QWidget()
        right.setMinimumWidth(420)
        right.setMaximumWidth(540)
        right_layout = QVBoxLayout(right)
        right_layout.addLayout(header)
        # right_layout.addWidget(self.stats)
        right_layout.addWidget(self.log)
        right_layout.addWidget(self.input)
        right_layout.addLayout(buttons)

        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 12, 0)
        layout.addWidget(self.orb, 3)
        layout.addWidget(right, 2)
        self.setCentralWidget(root)
        self.setStyleSheet(STYLE)

        self.refresh_status()
        self.add_line("ARC", f"{settings.SIGNATURE_RESPONSE} I am online.")
        self.input.setFocus()

    def start_wake(self):
        self.wake = WakeListener(self.engine, self.voice_box.isChecked)
        self.wake.heard.connect(self.run_text)
        greeter = getattr(self, "greeter", None)
        if greeter is not None and not greeter.isFinished():
            self.wake.paused = True
            greeter.finished.connect(lambda: setattr(self.wake, "paused", False))
        from PySide6.QtWidgets import QApplication
        QApplication.instance().aboutToQuit.connect(self._stop_wake)
        self.wake.start()

    def _stop_wake(self):
        self.wake.stop_flag = True
        if not self.wake.wait(5000):
            self.wake.terminate()


    def start_greeting(self):
        self.greeter = StartupGreeter(self.engine, self.voice_box.isChecked())
        self.greeter.reply.connect(lambda message: self.add_line("ARC", message))
        self.greeter.speaking.connect(self.orb.set_speaking)
        self.greeter.start()

    def add_line(self, who, text):
        color = "#00e5ff" if who == "ARC" else "#ffb300"
        self.log.append(
            f'<p><b style="color:{color}">{who}</b>&nbsp;&nbsp;'
            f'<span style="color:#d6f6ff">{html.escape(text)}</span></p>'
        )

    def set_status(self, text, color):
        self.status.setText(text)
        self.status.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 14px;")

    def refresh_status(self):
        if self.engine.emergency.active:
            self.set_status("EMERGENCY STOP", "#ff3d3d")
            self.orb.set_state("emergency")
        else:
            self.set_status("ONLINE", "#00ff9c")
            self.orb.set_state("online")

    def set_busy(self, busy):
        self.input.setEnabled(not busy)
        self.send_button.setEnabled(not busy)
        self.emergency_button.setEnabled(not busy)
        if busy:
            self.set_status("THINKING...", "#ffb300")
            self.orb.set_state("thinking")

    def send(self):
        text = self.input.text().strip()
        if text:
            self.input.clear()
            self.run_text(text)

    def run_text(self, text):
        if self.worker is not None:
            return
        self.add_line("YOU", text)
        self.set_busy(True)
        if getattr(self, "wake", None):
            self.wake.paused = True
        self.worker = Worker(self.engine, text, self.voice_box.isChecked())
        self.worker.reply.connect(lambda message: self.add_line("ARC", message))
        self.worker.speaking.connect(self.orb.set_speaking)
        self.worker.finished.connect(self.on_done)
        self.worker.start()

    def on_done(self):
        keep_running = self.worker.keep_running
        if getattr(self, "wake", None):
            self.wake.paused = False
        self.worker = None
        self.orb.set_speaking(False)
        self.set_busy(False)
        self.refresh_status()
        self.input.setFocus()
        if not keep_running:
            self.close()


def _start_warmup():
    """Model ko background mein pehle se load karo, taaki pehla reply slow na ho."""
    import threading
    import time

    def _wl(msg):
        try:
            import os
            os.makedirs(r"C:\ARC\logs", exist_ok=True)
            open(r"C:\ARC\logs\warmup.log", "a", encoding="utf-8").write(time.strftime("%H:%M:%S ") + msg + "\n")
        except Exception:
            pass

    def _warm():
        _wl("start")
        for _ in range(12):
            try:
                import ollama
                ollama.chat(
                    model="qwen2.5:7b",
                    messages=[{"role": "user", "content": "hi"}],
                    options={"num_predict": 1},
                    keep_alive="5m",
                )
                _wl("OK")
                return
            except Exception as e:
                _wl(repr(e))
                time.sleep(5)

    threading.Thread(target=_warm, daemon=True).start()


def main():
    app = QApplication(sys.argv)
    # startup passphrase off (2.0)
    engine = ArcEngine()
    window = ArcWindow(engine)
    window.show()
    _start_warmup()
    window.start_greeting()
    window.start_wake()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
