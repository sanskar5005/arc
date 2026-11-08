"""A.R.C. lock screen: orb + passphrase field. Wrong = red shake, correct = green."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QDialog, QLabel, QLineEdit, QVBoxLayout

from interface.orb import ArcOrb
from security import auth, session

MAX_TRIES = 3

INPUT_BASE = (
    "QLineEdit { background-color: rgba(5, 11, 20, 220); color: #ffffff; "
    "border: 1px solid %s; border-radius: 6px; padding: 8px; "
    "font-family: Consolas, monospace; font-size: 16px; }"
)
STYLE_OK = INPUT_BASE % "#00e5ff"
STYLE_BAD = INPUT_BASE % "#ff3d3d"
STYLE_GOOD = INPUT_BASE % "#00ff9c"
INFO_STYLE = (
    "QLabel { color: #ff3d3d; background: transparent; "
    "font-family: Consolas, monospace; font-size: 13px; font-weight: bold; }"
)


class LockScreen(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("A.R.C. Security")
        self.resize(900, 700)
        self.attempts = 0

        self.orb = ArcOrb()
        self.orb.show_hint = False
        self.orb.zoom = 0.85
        self.orb.set_state("locked")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.orb)

        self.input = QLineEdit(self.orb)
        self.input.setEchoMode(QLineEdit.Password)
        self.input.setAlignment(Qt.AlignCenter)
        self.input.setPlaceholderText("Enter passphrase")
        self.input.setStyleSheet(STYLE_OK)
        self.input.returnPressed.connect(self.check)

        self.info = QLabel("", self.orb)
        self.info.setAlignment(Qt.AlignCenter)
        self.info.setStyleSheet(INFO_STYLE)

        self.place_widgets()

    def place_widgets(self):
        w, h = self.width(), self.height()
        self.input.setGeometry(w // 2 - 160, int(h * 0.86), 320, 40)
        self.info.setGeometry(w // 2 - 200, int(h * 0.86) + 44, 400, 22)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.place_widgets()

    def showEvent(self, event):
        super().showEvent(event)
        self.input.setFocus()

    def check(self):
        text = self.input.text()
        self.input.clear()
        if not text:
            return

        if auth.verify(text):
            session.start()
            self.input.setEnabled(False)
            self.input.setStyleSheet(STYLE_GOOD)
            self.info.setText("")
            self.orb.set_state("success")
            QTimer.singleShot(1400, self.accept)
            return

        self.attempts += 1
        self.orb.set_state("denied")
        self.input.setStyleSheet(STYLE_BAD)
        left = MAX_TRIES - self.attempts
        if left <= 0:
            self.input.setEnabled(False)
            self.info.setText("Access denied.")
            QTimer.singleShot(1600, self.reject)
        else:
            self.info.setText(f"{left} tries left")
            QTimer.singleShot(1200, self.reset_state)

    def reset_state(self):
        self.orb.set_state("locked")
        self.input.setStyleSheet(STYLE_OK)


def ask_passphrase() -> bool:
    if not auth.is_set():
        return True
    if session.active():
        return True
    dialog = LockScreen()
    return dialog.exec() == QDialog.Accepted


def main():
    app = QApplication(sys.argv)
    granted = ask_passphrase()
    print("ACCESS GRANTED" if granted else "ACCESS DENIED")
    sys.exit(0 if granted else 1)


if __name__ == "__main__":
    main()
