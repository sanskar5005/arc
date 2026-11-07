"""A.R.C. HUD: reference-style animated dashboard (PySide6)."""

import math
import random
import sys
import time

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QApplication, QWidget

try:
    from interface.hud_stats import Stats, draw_side_panels, draw_voice_wave
except ImportError:
    from hud_stats import Stats, draw_side_panels, draw_voice_wave

COLORS = {
    "online": (0, 200, 255),
    "locked": (0, 200, 255),
    "thinking": (255, 179, 0),
    "emergency": (255, 61, 61),
    "denied": (255, 61, 61),
    "success": (0, 255, 156),
}
LABELS = {
    "online": "A.R.C. ONLINE",
    "locked": "AUTHENTICATION",
    "thinking": "PROCESSING",
    "emergency": "LOCKDOWN",
    "denied": "ACCESS DENIED",
    "success": "ACCESS GRANTED",
}
SPEEDS = {
    "online": 1.0,
    "locked": 0.8,
    "thinking": 4.0,
    "emergency": 0.25,
    "denied": 3.0,
    "success": 3.0,
}
BAND_LABELS = [
    ("APPS", 168), ("AI", 146), ("MEM", 190), ("SEC", 212),
    ("VOICE", 12), ("WAKE", -10), ("NET", -32), ("CFG", 34),
]


class ArcHud(QWidget):
    def __init__(self, show_corners: bool = True):
        super().__init__()
        self.state = "online"
        self.angle = 0.0
        self.pulse = 0.0
        self.show_corners = show_corners
        self.speaking = False
        self.level = 0.0
        self.stats = Stats()
        rng = random.Random(7)
        self.stars = [
            (rng.random(), rng.random(), rng.uniform(0.6, 1.8), rng.uniform(0, 6.28))
            for _ in range(110)
        ]
        self.setMinimumSize(320, 320)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)

    def set_state(self, state: str) -> None:
        self.state = state if state in COLORS else "online"

    def set_speaking(self, speaking: bool) -> None:
        self.speaking = bool(speaking)

    def tick(self) -> None:
        self.level += ((1.0 if self.speaking else 0.0) - self.level) * 0.15
        speed = SPEEDS[self.state]
        self.angle = (self.angle + 0.9 * speed) % 360
        self.pulse += 0.05 * (2.2 if self.state in ("thinking", "denied", "success") else 1.0)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        size = min(w, h)
        c = QPointF(w / 2, h / 2)
        R = size * 0.46
        base = COLORS[self.state]
        t = self.pulse

        def col(alpha):
            return QColor(base[0], base[1], base[2], alpha)

        def blob(cx, cy, rad, rgb, alpha):
            g = QRadialGradient(QPointF(cx, cy), rad)
            g.setColorAt(0, QColor(rgb[0], rgb[1], rgb[2], alpha))
            g.setColorAt(1, QColor(rgb[0], rgb[1], rgb[2], 0))
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(g))
            p.drawEllipse(QPointF(cx, cy), rad, rad)

        def ring(radius, width, segments, span, start, alpha, center=None):
            cx, cy = (center.x(), center.y()) if center else (c.x(), c.y())
            pen = QPen(col(alpha), width)
            pen.setCapStyle(Qt.FlatCap)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            rect = QRectF(cx - radius, cy - radius, 2 * radius, 2 * radius)
            step = 360 / segments
            for i in range(segments):
                p.drawArc(rect, int((start + i * step) * 16), int(span * 16))

        # Background: nebula + tare
        p.fillRect(self.rect(), QColor(2, 5, 12))
        blob(w * 0.18, h * 0.28, size * 0.75, (150, 20, 45), 110)
        blob(w * 0.34, h * 0.62, size * 0.70, (80, 30, 150), 120)
        blob(w * 0.5 + math.sin(t * 0.3) * 20, h * 0.5, size * 0.62, base, 85)
        blob(w * 0.82, h * 0.85, size * 0.55, (20, 40, 140), 70)
        for sx, sy, sz, ph in self.stars:
            a = int(90 + 110 * (0.5 + 0.5 * math.sin(t * 0.6 + ph)))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(200, 230, 255, a))
            p.drawEllipse(QPointF(sx * w, sy * h), sz, sz)

        # Bahar ke rings aur ticks
        ring(R, 1.5, 1, 359.9, 0, 150)
        ring(R * 0.965, 1, 1, 359.9, 0, 70)
        ring(R * 0.93, 3, 4, 52, -self.angle * 0.5, 210)
        ring(R * 0.89, 8, 120, 0.7, self.angle * 0.2, 110)

        # Button band
        band_r = R * 0.72
        band_w = R * 0.17
        ring(band_r, band_w, 24, 12, 0, 45)
        ring(band_r + band_w / 2, 1.2, 24, 12, 0, 170)
        ring(band_r - band_w / 2, 1.2, 24, 12, 0, 170)
        p.setFont(QFont("Consolas", max(7, int(size * 0.017)), QFont.Bold))
        p.setPen(col(230))
        for label, deg in BAND_LABELS:
            rad = math.radians(deg)
            x = c.x() + band_r * math.cos(rad)
            y = c.y() - band_r * math.sin(rad)
            p.drawText(QRectF(x - 32, y - 9, 64, 18), Qt.AlignCenter, label)

        # Glowing blade ring (photo ka main ring)
        r_big = R * 0.5
        ring(r_big, R * 0.11, 36, 7, -self.angle * 0.8, 55)
        ring(r_big, R * 0.065, 36, 7, -self.angle * 0.8, 255)
        ring(r_big + R * 0.08, 1.5, 1, 359.9, 0, 200)
        ring(r_big - R * 0.08, 1.5, 1, 359.9, 0, 200)
        ring(R * 0.37, 4, 90, 1, self.angle * 1.5, 160)
        ring(R * 0.31, 2, 40, 3, -self.angle * 0.4, 110)

        # Core glow (dhadakta hua)
        glow = 0.5 + 0.5 * math.sin(t)
        g = QRadialGradient(c, R * 0.5)
        g.setColorAt(0, col(int(120 + 100 * glow)))
        g.setColorAt(0.6, col(40))
        g.setColorAt(1, col(0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(g))
        p.drawEllipse(c, R * 0.5, R * 0.5)
        blob(
            c.x() + R * 0.18 * math.sin(t * 0.3),
            c.y() + R * 0.18 * math.cos(t * 0.25),
            R * 0.28, base, 90,
        )

        # Beech ka chhota ring (seconds)
        ring(R * 0.13, 2, 1, 359.9, 0, 200)
        sec = time.localtime().tm_sec
        pen = QPen(QColor(255, 255, 255, 230), 3)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        small = QRectF(c.x() - R * 0.13, c.y() - R * 0.13, R * 0.26, R * 0.26)
        p.drawArc(small, 90 * 16, -int(sec / 60 * 360 * 16))
        p.setPen(QColor(255, 255, 255))
        p.setFont(QFont("Consolas", max(9, int(size * 0.04)), QFont.Bold))
        p.drawText(small, Qt.AlignCenter, f"{sec:02d}")
        p.setPen(col(255))
        p.setFont(QFont("Consolas", max(7, int(size * 0.022)), QFont.Bold))
        p.drawText(
            QRectF(c.x() - R * 0.5, c.y() + R * 0.17, R, R * 0.12),
            Qt.AlignCenter, LABELS[self.state],
        )

        # Side stats aur bolte waqt voice wave
        draw_side_panels(p, self.stats, w, h, c, R, base, self.angle)
        draw_voice_wave(p, c, R, base, self.level)

        # Corner clocks (bade window mein hi dikhte hain)
        if self.show_corners and w >= 760 and h >= 480:
            tl = QPointF(72, 72)
            ring(40, 2, 1, 359.9, 0, 120, center=tl)
            ring(40, 3, 1, 100, -self.angle * 1.5, 255, center=tl)
            ring(32, 1, 1, 359.9, 0, 80, center=tl)
            p.setPen(QColor(255, 255, 255))
            p.setFont(QFont("Consolas", 12, QFont.Bold))
            p.drawText(
                QRectF(32, 48, 80, 48), Qt.AlignCenter,
                time.strftime("%I:%M") + "\n" + time.strftime("%p"),
            )
            p.setFont(QFont("Consolas", 26, QFont.Bold))
            p.drawText(
                QRectF(w - 300, 16, 280, 44),
                Qt.AlignRight | Qt.AlignVCenter, time.strftime("%H:%M"),
            )
            p.setFont(QFont("Consolas", 11, QFont.Bold))
            p.setPen(col(230))
            p.drawText(
                QRectF(w - 300, 60, 280, 20),
                Qt.AlignRight | Qt.AlignVCenter, time.strftime("%A").upper(),
            )
            p.setFont(QFont("Consolas", 9))
            p.setPen(QColor(150, 180, 190))
            p.drawText(
                QRectF(w - 300, 80, 280, 18),
                Qt.AlignRight | Qt.AlignVCenter, time.strftime("%d %B %Y").upper(),
            )


def main():
    app = QApplication(sys.argv)
    hud = ArcHud()
    hud.resize(1100, 680)
    hud.setWindowTitle("A.R.C. HUD demo")
    hud.show()

    states = ["online", "thinking", "denied", "success", "emergency"]
    index = [0]

    def cycle():
        index[0] = (index[0] + 1) % len(states)
        hud.set_state(states[index[0]])
        hud.set_speaking(index[0] % 2 == 0)

    timer = QTimer()
    timer.timeout.connect(cycle)
    timer.start(3500)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
