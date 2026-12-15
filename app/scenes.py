"""Temas com cenario: fundo animado desenhado atras de todo o app (arte original)."""
import math
import random

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget

# key: label, accent, bg top, bg bottom, surface, hover
SCENES = {
    "natal":     ("Natal", "#E3473B", "#0F2A1E", "#081A12", "#143826", "#1C4A33"),
    "ano_novo":  ("Ano Novo", "#E8C26A", "#14121C", "#07070B", "#17151F", "#24212F"),
    "halloween": ("Halloween", "#FF8A2B", "#2A1640", "#0E0716", "#21122F", "#2D1940"),
    "vidro":     ("Vidro (estilo Apple)", "#0A84FF", "#1C1C22", "#121216", "#232329", "#2E2E36"),
    "neon":      ("Arcade Neon", "#00E5F0", "#1A0B33", "#07060F", "#120E26", "#1D1640"),
    "sakura":    ("Sakura", "#FF8FB8", "#3A1A2C", "#1C0E17", "#36192A", "#462236"),
    "aurora":    ("Aurora", "#3BE3B0", "#06131A", "#040B10", "#0C1F2A", "#132B38"),
    "mecha":     ("Cyber Mecha", "#FFD400", "#15181D", "#0B0D10", "#15181D", "#1E232A"),
}


class SceneBackdrop(QWidget):
    """Fica atras das paginas (lower) e desenha o cenario; ignora o mouse."""

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.scene = ""
        self.t = 0.0
        self.rng = random.Random(7)
        self.parts = []
        self.bursts = []
        self.timer = QTimer(self, interval=50)
        self.timer.timeout.connect(self._tick)
        parent.installEventFilter(self)
        self.lower()

    def eventFilter(self, obj, ev) -> bool:
        if obj is self.parent() and ev.type() == ev.Type.Resize:
            self.setGeometry(obj.rect())
            self.lower()
        return False

    def set_scene(self, key: str) -> None:
        self.scene = key if key in SCENES else ""
        r = self.rng
        n = {"natal": 90, "ano_novo": 70, "sakura": 45, "halloween": 6}.get(self.scene, 0)
        self.parts = [[r.random(), r.random(), 0.4 + r.random(), r.random() * 6.28, r.randrange(4)] for _ in range(n)]
        self.bursts = []
        self.setVisible(bool(self.scene))
        self.setGeometry(self.parent().rect())
        self.lower()
        if self.scene:
            self.timer.start()
        else:
            self.timer.stop()
        self.update()

    def _tick(self) -> None:
        if not self.window().isVisible() or self.window().isMinimized():
            return
        self.t += 0.05
        s = self.scene
        for q in self.parts:
            if s == "natal":
                q[1] += 0.0016 * q[2]
                q[0] += math.sin(self.t + q[3]) * 0.0005
            elif s == "ano_novo":
                q[1] += 0.0022 * q[2]
                q[3] += 0.15
            elif s == "sakura":
                q[1] += 0.0013 * q[2]
                q[0] += 0.0009 + math.sin(self.t * 0.8 + q[3]) * 0.0007
                q[3] += 0.04
            elif s == "halloween":
                q[0] += 0.0012 * q[2]
                q[1] = 0.12 + 0.2 * (q[3] / 6.28) + math.sin(self.t * 1.3 + q[3]) * 0.02
            if q[1] > 1.03:
                q[1] = -0.03
                q[0] = self.rng.random()
            if q[0] > 1.05:
                q[0] = -0.05
        if s == "ano_novo":
            if self.rng.random() < 0.035 and len(self.bursts) < 4:
                self.bursts.append([0.15 + self.rng.random() * 0.7, 0.1 + self.rng.random() * 0.35, 0.0,
                                    self.rng.choice(["#E8C26A", "#FF7AA8", "#8FD3FF", "#FFFFFF"])])
            for b in self.bursts:
                b[2] += 0.035
            self.bursts = [b for b in self.bursts if b[2] < 1.0]
        self.update()

    # ------------------------------------------------------------ desenho
    def paintEvent(self, _e) -> None:
        if not self.scene:
            return
        _label, acc, top, bot, _s, _h = SCENES[self.scene]
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        g = QLinearGradient(0, 0, 0, h)
        g.setColorAt(0, QColor(top))
        g.setColorAt(1, QColor(bot))
        p.fillRect(self.rect(), g)
        getattr(self, "_draw_" + self.scene)(p, w, h, QColor(acc))
        p.end()

    def _glow(self, p, x, y, r, color, alpha) -> None:
        c = QColor(color)
        g = QRadialGradient(QPointF(x, y), r)
        c.setAlpha(alpha)
        g.setColorAt(0, c)
        c.setAlpha(0)
        g.setColorAt(1, c)
        p.setPen(Qt.NoPen)
        p.setBrush(g)
        p.drawEllipse(QPointF(x, y), r, r)

    def _draw_natal(self, p, w, h, acc) -> None:
        p.setPen(Qt.NoPen)
        for x, y, z, _ph, _k in self.parts:
            c = QColor(255, 255, 255, int(90 + 120 * (z - 0.4)))
            p.setBrush(c)
            p.drawEllipse(QPointF(x * w, y * h), 1.2 + z * 1.6, 1.2 + z * 1.6)
        # cordao de luzes no topo
        path = QPainterPath(QPointF(0, 10))
        n = max(8, w // 70)
        for i in range(n):
            x0, x1 = i * w / n, (i + 1) * w / n
            path.quadTo(QPointF((x0 + x1) / 2, 30), QPointF(x1, 10))
        p.setPen(QPen(QColor("#2C5A40"), 2))
        p.setBrush(Qt.NoBrush)
        p.drawPath(path)
        cols = ["#E3473B", "#F6C945", "#4FD18B", "#5AA9FF"]
        for i in range(n):
            x = (i + 0.5) * w / n
            on = (int(self.t * 2) + i) % 3 != 0
            c = QColor(cols[i % 4])
            self._glow(p, x, 22, 14 if on else 6, c, 150 if on else 50)
            p.setBrush(c if on else c.darker(220))
            p.drawEllipse(QPointF(x, 22), 4, 5)
        self._glow(p, w * 0.5, h * 1.1, h * 0.6, acc, 40)

    def _draw_ano_novo(self, p, w, h, acc) -> None:
        for bx, by, t, col in self.bursts:
            c = QColor(col)
            c.setAlpha(int(255 * (1 - t)))
            p.setPen(QPen(c, 2.2, Qt.SolidLine, Qt.RoundCap))
            for a in range(18):
                ang = a / 18 * 6.283
                r0, r1 = 120 * t * 0.6, 120 * t
                cx, cy = bx * w, by * h + 30 * t * t
                p.drawLine(QPointF(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0),
                           QPointF(cx + math.cos(ang) * r1, cy + math.sin(ang) * r1))
            self._glow(p, bx * w, by * h, 90 * t + 10, c, int(70 * (1 - t)))
        p.setPen(Qt.NoPen)
        cols = [QColor("#E8C26A"), QColor("#FFFFFF"), QColor("#C9A24A"), QColor("#FF7AA8")]
        for x, y, z, ph, k in self.parts:
            c = QColor(cols[k])
            c.setAlpha(150)
            p.setBrush(c)
            p.save()
            p.translate(x * w, y * h)
            p.rotate(math.degrees(ph))
            p.drawRoundedRect(QRectF(-2.5, -4.5 * abs(math.cos(ph)) - 0.5, 5, 9 * abs(math.cos(ph)) + 1), 1, 1)
            p.restore()

    def _draw_halloween(self, p, w, h, acc) -> None:
        mx, my = w * 0.42, 70
        self._glow(p, mx, my, 170, QColor("#FFB25E"), 70)
        p.setBrush(QColor("#FFE9B8"))
        p.drawEllipse(QPointF(mx, my), 52, 52)
        p.setBrush(QColor(230, 200, 150, 90))
        for dx, dy, r in ((-16, -10, 9), (14, 12, 7), (6, -22, 5)):
            p.drawEllipse(QPointF(mx + dx, my + dy), r, r)
        p.setBrush(QColor("#0A0410"))
        for x, y, z, ph, _k in self.parts:
            flap = math.sin(self.t * 9 + ph) * 6 * z
            cx, cy, s = x * w, y * h, 0.8 + z * 0.6
            path = QPainterPath(QPointF(cx, cy))
            path.quadTo(QPointF(cx - 10 * s, cy - 8 * s - flap), QPointF(cx - 22 * s, cy - 2 * s - flap))
            path.quadTo(QPointF(cx - 12 * s, cy + 2 * s), QPointF(cx, cy + 5 * s))
            path.quadTo(QPointF(cx + 12 * s, cy + 2 * s), QPointF(cx + 22 * s, cy - 2 * s - flap))
            path.quadTo(QPointF(cx + 10 * s, cy - 8 * s - flap), QPointF(cx, cy))
            p.drawPath(path)
        for i in range(3):  # nevoa roxa
            self._glow(p, w * (0.2 + i * 0.3) + math.sin(self.t * 0.3 + i) * 40, h + 20, 260,
                       QColor("#7B3FB8"), 60)
        for i, x in enumerate((40, 92)):  # aboboras
            y, r = h - 34, 26 - i * 6
            self._glow(p, x, y, r * 2.2, acc, 70 + int(25 * math.sin(self.t * 3 + i)))
            p.setBrush(acc)
            p.drawEllipse(QPointF(x, y), r * 1.25, r)
            p.setBrush(QColor("#3A1600"))
            p.drawPolygon([QPointF(x - r * .55, y - r * .1), QPointF(x - r * .3, y - r * .45), QPointF(x - r * .05, y - r * .1)])
            p.drawPolygon([QPointF(x + r * .05, y - r * .1), QPointF(x + r * .3, y - r * .45), QPointF(x + r * .55, y - r * .1)])
            p.drawChord(QRectF(x - r * .6, y - r * .1, r * 1.2, r * .7), 180 * 16, 180 * 16)
            p.setBrush(QColor("#3C6B2A"))
            p.drawRect(QRectF(x - 2, y - r - 6, 4, 8))

    def _draw_vidro(self, p, w, h, acc) -> None:
        a = self.t * 0.15
        self._glow(p, w * (0.18 + 0.05 * math.sin(a)), h * (0.2 + 0.05 * math.cos(a)), w * 0.42, acc, 95)
        self._glow(p, w * (0.85 + 0.04 * math.cos(a)), h * (0.85 + 0.04 * math.sin(a * 1.3)), w * 0.45,
                   QColor("#BF5AF2"), 80)
        self._glow(p, w * 0.55, h * 0.45, w * 0.3, QColor("#64D2FF"), 35)

    def _draw_neon(self, p, w, h, acc) -> None:
        hz = h * 0.62
        self._glow(p, w / 2, hz, w * 0.5, QColor("#FF2BD6"), 70)
        pen = QPen(QColor(255, 43, 214, 110), 1.4)
        p.setPen(pen)
        for i in range(-12, 13):
            p.drawLine(QPointF(w / 2, hz), QPointF(w / 2 + i * w / 8, h))
        off = (self.t * 0.6) % 1.0
        for i in range(12):
            f = ((i + off) / 12) ** 2
            y = hz + (h - hz) * f
            p.drawLine(QPointF(0, y), QPointF(w, y))
        p.setPen(QPen(acc, 2))
        p.drawLine(QPointF(0, hz), QPointF(w, hz))
        self._glow(p, w * 0.12, h * 0.15, 220, acc, 35)

    def _draw_sakura(self, p, w, h, acc) -> None:
        self._glow(p, w * 0.8, h * 0.95, w * 0.6, QColor("#FF9E7A"), 55)
        p.setPen(Qt.NoPen)
        for x, y, z, ph, _k in self.parts:
            c = QColor("#FFB7CF")
            c.setAlpha(int(110 + 110 * (z - 0.4)))
            p.setBrush(c)
            p.save()
            p.translate(x * w, y * h)
            p.rotate(math.degrees(ph))
            s = 3 + z * 3.5
            path = QPainterPath(QPointF(-s, 0))
            path.quadTo(QPointF(0, -s * 0.9), QPointF(s, 0))
            path.quadTo(QPointF(0, s * 0.9), QPointF(-s, 0))
            p.drawPath(path)
            p.restore()

    def _draw_aurora(self, p, w, h, acc) -> None:
        p.setBrush(Qt.NoBrush)
        for i, (col, base, amp) in enumerate((("#3BE3B0", 0.28, 60), ("#7A5CFF", 0.40, 50), ("#22B8FF", 0.20, 40))):
            c = QColor(col)
            for k, (width, alpha) in enumerate(((90, 22), (50, 30), (18, 45))):
                c.setAlpha(alpha)
                p.setPen(QPen(c, width, Qt.SolidLine, Qt.RoundCap))
                path = QPainterPath()
                for sx in range(0, w + 40, 40):
                    y = h * base + math.sin(sx / 180 + self.t * 0.35 + i * 2) * amp + math.sin(sx / 70 + self.t * 0.6) * 10
                    path.moveTo(sx, y) if sx == 0 else path.lineTo(sx, y)
                p.drawPath(path)
        p.setPen(Qt.NoPen)
        rnd = random.Random(3)
        for _ in range(80):
            p.setBrush(QColor(255, 255, 255, rnd.randint(40, 160)))
            p.drawEllipse(QPointF(rnd.random() * w, rnd.random() * h * 0.7), 1, 1)

    def _draw_mecha(self, p, w, h, acc) -> None:
        c = QColor(acc)
        c.setAlpha(28)
        p.setPen(QPen(c, 1))
        for x in range(0, w, 48):
            p.drawLine(x, 0, x, h)
        for y in range(0, h, 48):
            p.drawLine(0, y, w, y)
        c.setAlpha(150)
        p.setPen(QPen(c, 2))
        m, L = 10, 26
        for x, y, dx, dy in ((m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)):
            p.drawLine(QPointF(x, y), QPointF(x + L * dx, y))
            p.drawLine(QPointF(x, y), QPointF(x, y + L * dy))
        sy = (self.t * 60) % h
        g = QLinearGradient(0, sy - 40, 0, sy)
        c.setAlpha(0)
        g.setColorAt(0, c)
        c.setAlpha(40)
        g.setColorAt(1, c)
        p.fillRect(QRectF(0, sy - 40, w, 40), g)
        c.setAlpha(120)
        p.setPen(c)
        f = QFont("Consolas")
        f.setPixelSize(10)
        p.setFont(f)
        p.drawText(QRectF(w - 210, h - 26, 190, 14), Qt.AlignRight, f"SYS.WALL // {int(self.t * 10) % 1000:03d}")
