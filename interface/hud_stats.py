"""HUD ke liye asli system stats, side gauges aur voice wave."""

import math
import subprocess
import threading
import time

import psutil
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPen


class Stats:
    """Asli data background thread mein har 2 second mein update hota hai."""

    def __init__(self):
        self.cpu = 0.0
        self.ram = 0.0
        self.disk = 0.0
        self.gpu_temp = None
        self.gpu_load = None
        self.battery = None
        self.disp = {}
        psutil.cpu_percent(None)
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while True:
            try:
                self.cpu = psutil.cpu_percent(None)
                self.ram = psutil.virtual_memory().percent
                self.disk = psutil.disk_usage("C:/").percent
                battery = psutil.sensors_battery()
                self.battery = battery.percent if battery else None
                self._read_gpu()
            except Exception:
                pass
            time.sleep(2)

    def _read_gpu(self):
        try:
            out = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=temperature.gpu,utilization.gpu",
                    "--format=csv,noheader,nounits",
                ],
                capture_output=True,
                text=True,
                timeout=3,
                creationflags=subprocess.CREATE_NO_WINDOW,
            ).stdout.strip()
            temp, load = [float(x) for x in out.split(",")[:2]]
            self.gpu_temp, self.gpu_load = temp, load
        except Exception:
            self.gpu_temp, self.gpu_load = None, None


def _gauge(p, stats, key, base, cx, cy, r, frac, text, label, angle, warn=True):
    frac = max(0.0, min(1.0, frac))
    shown = stats.disp.get(key, 0.0)
    shown += (frac - shown) * 0.1
    stats.disp[key] = shown

    color = QColor(base[0], base[1], base[2])
    if warn and frac >= 0.85:
        color = QColor(255, 61, 61)
    elif warn and frac >= 0.7:
        color = QColor(255, 179, 0)

    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(base[0], base[1], base[2], 90), 1.5))
    p.drawEllipse(QPointF(cx, cy), r, r)

    rect = QRectF(cx - r, cy - r, 2 * r, 2 * r)
    pen = QPen(color, 5)
    pen.setCapStyle(Qt.RoundCap)
    p.setPen(pen)
    p.drawArc(rect, 90 * 16, -int(shown * 360 * 16))

    outer = QRectF(cx - r - 7, cy - r - 7, 2 * r + 14, 2 * r + 14)
    p.setPen(QPen(QColor(base[0], base[1], base[2], 200), 2))
    p.drawArc(outer, int(-angle * 2 * 16), 20 * 16)

    p.setPen(QColor(255, 255, 255))
    p.setFont(QFont("Consolas", max(9, int(r * 0.34)), QFont.Bold))
    p.drawText(rect, Qt.AlignCenter, text)

    p.setPen(QColor(base[0], base[1], base[2], 230))
    p.setFont(QFont("Consolas", 8, QFont.Bold))
    p.drawText(QRectF(cx - 60, cy + r + 10, 120, 16), Qt.AlignCenter, label)


def draw_side_panels(p, stats, w, h, c, R, base, angle):
    x_left = c.x() - R * 1.22
    x_right = c.x() + R * 1.22
    r = min(40, R * 0.13)
    if x_left < 75 or x_right + r + 20 > w:
        return

    ys = [c.y() - R * 0.5, c.y(), c.y() + R * 0.5]

    p.setPen(QPen(QColor(base[0], base[1], base[2], 60), 1))
    for y in ys:
        p.drawLine(QPointF(x_left + r + 12, y), QPointF(c.x() - R * 1.02, y))
        p.drawLine(QPointF(x_right - r - 12, y), QPointF(c.x() + R * 1.02, y))

    _gauge(p, stats, "cpu", base, x_left, ys[0], r, stats.cpu / 100,
           f"{stats.cpu:.0f}%", "CPU", angle)
    _gauge(p, stats, "ram", base, x_left, ys[1], r, stats.ram / 100,
           f"{stats.ram:.0f}%", "RAM", angle)
    _gauge(p, stats, "disk", base, x_left, ys[2], r, stats.disk / 100,
           f"{stats.disk:.0f}%", "STORAGE C:", angle)

    temp, load, bat = stats.gpu_temp, stats.gpu_load, stats.battery
    _gauge(p, stats, "gpu_temp", base, x_right, ys[0], r,
           (temp or 0) / 100, f"{temp:.0f}C" if temp is not None else "N/A",
           "GPU TEMP", angle)
    _gauge(p, stats, "gpu_load", base, x_right, ys[1], r,
           (load or 0) / 100, f"{load:.0f}%" if load is not None else "N/A",
           "GPU LOAD", angle)
    _gauge(p, stats, "battery", base, x_right, ys[2], r,
           (bat or 0) / 100, f"{bat:.0f}%" if bat is not None else "N/A",
           "BATTERY", angle, warn=False)


def draw_voice_wave(p, c, R, base, level):
    """A.R.C. bolte waqt core ke around ghoomta hua equalizer."""
    if level < 0.02:
        return
    now = time.time()
    tint = QColor(
        (base[0] + 255) // 2, (base[1] + 255) // 2, (base[2] + 255) // 2,
        int(230 * level),
    )
    pen = QPen(tint, 2)
    pen.setCapStyle(Qt.RoundCap)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    r0 = R * 0.16
    for i in range(72):
        a = math.radians(i * 5)
        amp = abs(math.sin(now * 9 + i * 0.7) * math.sin(now * 5.3 + i * 0.31))
        r1 = r0 + R * (0.015 + 0.10 * amp) * level
        p.drawLine(
            QPointF(c.x() + r0 * math.cos(a), c.y() - r0 * math.sin(a)),
            QPointF(c.x() + r1 * math.cos(a), c.y() - r1 * math.sin(a)),
        )
