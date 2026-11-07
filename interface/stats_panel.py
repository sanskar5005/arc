"""Dashboard stats panel: asli CPU, RAM, disk, GPU aur battery gauges."""

import subprocess
import threading
import time

import psutil
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

GAUGES = [
    ("cpu", "CPU"),
    ("ram", "RAM"),
    ("disk", "DISK C:"),
    ("gpu_temp", "GPU TEMP"),
    ("gpu_load", "GPU LOAD"),
    ("battery", "BATTERY"),
]


class StatsPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.color = (0, 200, 255)
        self.angle = 0.0
        self.data = {key: (0.0, "...") for key, _ in GAUGES}
        self.shown = {key: 0.0 for key, _ in GAUGES}
        self.setFixedHeight(150)
        psutil.cpu_percent(None)
        threading.Thread(target=self._loop, daemon=True).start()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)

    def set_color(self, rgb) -> None:
        self.color = rgb

    def _loop(self):
        while True:
            try:
                self.data = self._read()
            except Exception:
                pass
            time.sleep(2)

    def _read(self):
        data = {}
        cpu = psutil.cpu_percent(None)
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage("C:/").percent
        battery = psutil.sensors_battery()
        data["cpu"] = (cpu / 100, f"{cpu:.0f}%")
        data["ram"] = (ram / 100, f"{ram:.0f}%")
        data["disk"] = (disk / 100, f"{disk:.0f}%")
        if battery:
            data["battery"] = (battery.percent / 100, f"{battery.percent:.0f}%")
        else:
            data["battery"] = (0.0, "N/A")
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
            data["gpu_temp"] = (temp / 100, f"{temp:.0f}C")
            data["gpu_load"] = (load / 100, f"{load:.0f}%")
        except Exception:
            data["gpu_temp"] = (0.0, "N/A")
            data["gpu_load"] = (0.0, "N/A")
        return data

    def tick(self) -> None:
        self.angle = (self.angle + 1.5) % 360
        for key, _ in GAUGES:
            target = max(0.0, min(1.0, self.data.get(key, (0.0, ""))[0]))
            self.shown[key] += (target - self.shown[key]) * 0.1
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        cols, rows = 3, 2
        cw, ch = w / cols, h / rows
        r = min(cw * 0.3, ch * 0.3)
        base = self.color

        for idx, (key, label) in enumerate(GAUGES):
            col, row = idx % cols, idx // cols
            cx = cw * col + cw / 2
            cy = ch * row + r + 8
            frac, text = self.data.get(key, (0.0, "..."))
            shown = self.shown[key]

            color = QColor(base[0], base[1], base[2])
            if key != "battery":
                if frac >= 0.85:
                    color = QColor(255, 61, 61)
                elif frac >= 0.7:
                    color = QColor(255, 179, 0)

            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(base[0], base[1], base[2], 90), 1.5))
            p.drawEllipse(QPointF(cx, cy), r, r)

            rect = QRectF(cx - r, cy - r, 2 * r, 2 * r)
            pen = QPen(color, 4)
            pen.setCapStyle(Qt.RoundCap)
            p.setPen(pen)
            p.drawArc(rect, 90 * 16, -int(shown * 360 * 16))

            outer = QRectF(cx - r - 5, cy - r - 5, 2 * r + 10, 2 * r + 10)
            p.setPen(QPen(QColor(base[0], base[1], base[2], 200), 1.5))
            p.drawArc(outer, int(-self.angle * 2 * 16), 20 * 16)

            p.setPen(QColor(255, 255, 255))
            p.setFont(QFont("Consolas", max(7, int(r * 0.38)), QFont.Bold))
            p.drawText(rect, Qt.AlignCenter, text)

            p.setPen(QColor(base[0], base[1], base[2], 230))
            p.setFont(QFont("Consolas", 8, QFont.Bold))
            p.drawText(QRectF(cx - cw / 2, cy + r + 4, cw, 14), Qt.AlignCenter, label)
