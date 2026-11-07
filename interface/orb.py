"""A.R.C. Orb: 3D particle sphere with orbit rings (PySide6)."""

import math
import random
import sys
import time

from PySide6.QtCore import QRectF, QPointF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QApplication, QWidget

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
RING_TILTS = [(0.0, 0.0), (1.1, 0.4), (-0.9, 1.3), (0.5, 2.2)]
RING_RADII = [1.30, 1.42, 1.54, 1.66]
RING_SPEEDS = [0.6, -0.45, 0.35, -0.8]
RING_POINTS = 90


def make_particles():
    rng = random.Random(11)
    shell = []
    count = 460
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(count):
        y = 1 - 2 * (i + 0.5) / count
        r = math.sqrt(1 - y * y)
        theta = golden * i
        k = 1 + rng.uniform(-0.04, 0.04)
        shell.append((math.cos(theta) * r * k, y * k, math.sin(theta) * r * k))
    core = []
    while len(core) < 120:
        x, y, z = rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)
        if x * x + y * y + z * z <= 1:
            core.append((x * 0.5, y * 0.5, z * 0.5))
    return shell, core


class ArcOrb(QWidget):
    def __init__(self):
        super().__init__()
        self.state = "online"
        self.speaking = False
        self.level = 0.0
        self.yaw = 0.0
        self.pitch_off = 0.0
        self.zoom = 1.0
        self.t = 0.0
        self.ring_phase = 0.0
        self.drag = None
        self.shell, self.core = make_particles()
        self.pens = {}
        self.setMinimumSize(320, 320)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)

    def set_state(self, state: str) -> None:
        self.state = state if state in COLORS else "online"

    def set_speaking(self, speaking: bool) -> None:
        self.speaking = bool(speaking)

    def tick(self) -> None:
        speed = SPEEDS[self.state]
        busy = self.speaking or self.drag is not None or self.state != "online"
        if not self.isVisible() or self.window().isMinimized():
            wanted = 250
        elif busy:
            wanted = 33
        else:
            wanted = 66
        if self.timer.interval() != wanted:
            self.timer.setInterval(wanted)
        dt = wanted / 1000.0
        self.t += dt
        self.ring_phase += dt * speed
        if self.drag is None:
            self.yaw += 0.012 * speed * (dt / 0.033)
        self.level += ((1.0 if self.speaking else 0.0) - self.level) * 0.15
        if wanted < 250:
            self.update()

    def mousePressEvent(self, event):
        self.drag = event.position()

    def mouseMoveEvent(self, event):
        if self.drag is not None:
            pos = event.position()
            self.yaw += (pos.x() - self.drag.x()) * 0.01
            self.pitch_off = max(-1.2, min(1.2, self.pitch_off + (pos.y() - self.drag.y()) * 0.01))
            self.drag = pos

    def mouseReleaseEvent(self, event):
        self.drag = None

    def wheelEvent(self, event):
        factor = 1.1 if event.angleDelta().y() > 0 else 0.9
        self.zoom = max(0.5, min(2.2, self.zoom * factor))

    def pen_for(self, size_bucket, alpha_bucket, base, bright=False):
        key = (self.state, size_bucket, alpha_bucket, bright)
        pen = self.pens.get(key)
        if pen is None:
            alpha = 30 + alpha_bucket * 20
            if bright:
                color = QColor(255, 255, 255, alpha)
            else:
                color = QColor(base[0], base[1], base[2], alpha)
            pen = QPen(color, 1.2 + size_bucket * 0.9)
            pen.setCapStyle(Qt.RoundCap)
            self.pens[key] = pen
        return pen

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        size = min(w, h)
        R = size * 0.26 * self.zoom
        base = COLORS[self.state]
        now = time.time()
        lvl = self.level
        cx = w / 2 + (math.sin(now * 45) * 6 if self.state == "denied" else 0)
        cy = h / 2

        # Background aur glow
        p.fillRect(self.rect(), QColor(2, 5, 12))
        g = QRadialGradient(QPointF(cx, cy), R * 2.2)
        glow = int(60 + 50 * lvl + 20 * math.sin(self.t * 1.5))
        g.setColorAt(0, QColor(base[0], base[1], base[2], glow))
        g.setColorAt(1, QColor(base[0], base[1], base[2], 0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(g))
        p.drawEllipse(QPointF(cx, cy), R * 2.2, R * 2.2)
        p.setBrush(Qt.NoBrush)

        # 3D projection
        cyaw, syaw = math.cos(self.yaw), math.sin(self.yaw)
        pitch = 0.35 + 0.1 * math.sin(self.t * 0.4) + self.pitch_off
        cp, sp = math.cos(pitch), math.sin(pitch)

        def project(x, y, z):
            x1 = x * cyaw + z * syaw
            z1 = -x * syaw + z * cyaw
            y1 = y * cp - z1 * sp
            z2 = y * sp + z1 * cp
            f = 3.0 / (3.0 - z2)
            return cx + x1 * R * f, cy - y1 * R * f, z2, f

        def buckets(z2, f):
            depth = max(0.0, min(1.0, (z2 + 1.7) / 3.4))
            return min(2, int(max(0.0, f - 0.75) / 0.4)), int(depth * 11)

        # Shell particles
        for idx, (x, y, z) in enumerate(self.shell):
            s = 1 + lvl * 0.12 * abs(math.sin(now * 8 + idx * 0.37))
            sx, sy, z2, f = project(x * s, y * s, z * s)
            sb, ab = buckets(z2, f)
            p.setPen(self.pen_for(sb, ab, base))
            p.drawPoint(QPointF(sx, sy))

        # Core particles
        for idx, (x, y, z) in enumerate(self.core):
            s = 1 + lvl * 0.2 * abs(math.sin(now * 10 + idx * 0.53))
            sx, sy, z2, f = project(x * s, y * s, z * s)
            sb, ab = buckets(z2, f)
            p.setPen(self.pen_for(sb, min(11, ab + 2), base))
            p.drawPoint(QPointF(sx, sy))

        # Orbit rings
        for j in range(4):
            tx, tz = RING_TILTS[j]
            ctx, stx, ctz, stz = math.cos(tx), math.sin(tx), math.cos(tz), math.sin(tz)
            rad = RING_RADII[j] * (1 + lvl * 0.06)
            for i in range(RING_POINTS):
                a = i * 2 * math.pi / RING_POINTS + self.ring_phase * RING_SPEEDS[j]
                x = math.cos(a) * rad
                zr = math.sin(a) * rad
                y1 = -zr * stx
                z1 = zr * ctx
                x2 = x * ctz - y1 * stz
                y2 = x * stz + y1 * ctz
                sx, sy, z2, f = project(x2, y2, z1)
                sb, ab = buckets(z2, f)
                if i % 30 == 0:
                    p.setPen(self.pen_for(3, max(ab, 6), base, bright=True))
                else:
                    p.setPen(self.pen_for(0, ab, base))
                p.drawPoint(QPointF(sx, sy))

        # Bahar ke patle arcs
        p.setPen(QPen(QColor(base[0], base[1], base[2], 120), 1.2))
        outer = QRectF(cx - R * 2.05, cy - R * 2.05, R * 4.1, R * 4.1)
        for k in range(3):
            p.drawArc(outer, int((-self.ring_phase * 40 + k * 120) * 16), 70 * 16)

        # Title aur state
        title_font = QFont("Consolas", max(12, int(size * 0.032)), QFont.Bold)
        title_font.setLetterSpacing(QFont.AbsoluteSpacing, 6)
        p.setFont(title_font)
        p.setPen(QColor(255, 255, 255))
        p.drawText(QRectF(0, h * 0.04, w, 40), Qt.AlignCenter, "A.R.C.")
        small_font = QFont("Consolas", max(8, int(size * 0.016)), QFont.Bold)
        small_font.setLetterSpacing(QFont.AbsoluteSpacing, 3)
        p.setFont(small_font)
        p.setPen(QColor(base[0], base[1], base[2], 255))
        p.drawText(QRectF(0, h * 0.04 + 38, w, 22), Qt.AlignCenter, LABELS[self.state])
        p.setFont(QFont("Consolas", 9))
        p.setPen(QColor(90, 120, 130))
        if getattr(self, "show_hint", True):
            p.drawText(QRectF(0, h - 30, w, 20), Qt.AlignCenter, "Drag = ghumao   |   Scroll = zoom")


def main():
    app = QApplication(sys.argv)
    orb = ArcOrb()
    orb.resize(900, 700)
    orb.setWindowTitle("A.R.C. Orb demo")
    orb.show()

    states = ["online", "thinking", "denied", "success", "emergency"]
    index = [0]

    def cycle():
        index[0] = (index[0] + 1) % len(states)
        orb.set_state(states[index[0]])
        orb.set_speaking(index[0] % 2 == 0)

    timer = QTimer()
    timer.timeout.connect(cycle)
    timer.start(4000)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
