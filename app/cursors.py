"""Cursor do mouse: pacotes desenhados pelo proprio app (arte original), gerados como .cur
com varios tamanhos e aplicados no Windows pelo registro (HKCU\\Control Panel\\Cursors).
"Voltar ao padrao" restaura exatamente o que o usuario tinha antes."""
from __future__ import annotations

import ctypes
import logging
import math
import struct
import sys
from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QCursor, QFont, QIcon, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
                               QWidget)

import ui_v3 as v3

log = logging.getLogger("souzapaper.cursors")

# papel do Windows -> (desenho, hotspot em unidades de 32)
ROLES = {
    "Arrow": ("arrow", (4, 3)), "Hand": ("hand", (13, 3)), "IBeam": ("ibeam", (16, 16)),
    "Wait": ("wait", (16, 16)), "AppStarting": ("busy", (4, 3)), "No": ("no", (16, 16)),
    "Crosshair": ("cross", (16, 16)), "SizeAll": ("move", (16, 16)), "SizeNS": ("ns", (16, 16)),
    "SizeWE": ("we", (16, 16)), "SizeNWSE": ("nwse", (16, 16)), "SizeNESW": ("nesw", (16, 16)),
    "Help": ("help", (4, 3)), "UpArrow": ("up", (16, 3)), "NWPen": ("pen", (4, 28)),
}
SHOW = ["Arrow", "Hand", "IBeam", "Wait", "AppStarting", "No", "Help", "SizeAll", "SizeWE", "SizeNWSE",
        "Crosshair", "NWPen"]

# pacote: nome, descricao, preenchimento, contorno, destaque, estilo
PACKS = {
    "clean_white": ("Clean Branco", "Sem cauda, limpo, contorno preto", "#FFFFFF", "#111111", "#2F7BF5", "clean"),
    "clean_black": ("Clean Preto", "Sem cauda, escuro, contorno branco", "#111111", "#FFFFFF", "#4CA3FF", "clean"),
    "neon":        ("Neon", "Escuro com brilho ciano", "#0B0F1A", "#38F0FF", "#FF3BD4", "neon"),
    "gamer":       ("Gamer Vermelho", "Vermelho forte com contorno preto", "#E5242F", "#0A0A0A", "#FF6A3D", "clean"),
    "sword":       ("Espada Pixel", "Espada em pixel art no lugar da seta", "#9EE7F2", "#1B1B1B", "#5ED3E6", "pixel"),
    "gold":        ("Dourado", "Preto com contorno dourado", "#121212", "#E8C26A", "#E8C26A", "clean"),
    "pink":        ("Rosa", "Rosa suave com coraçãozinho", "#FF8FB8", "#FFFFFF", "#FF4F8B", "cute"),
}
SIZES = {"normal": ("Normal", 32), "grande": ("Grande", 48), "enorme": ("Enorme", 64)}


# ============================================================ desenho
def _arrow_path() -> QPainterPath:
    """Seta sem cauda (formato de dardo com base curva)."""
    p = QPainterPath(QPointF(4, 3))
    p.lineTo(24.5, 15.2)
    p.quadTo(QPointF(16.5, 15.8), QPointF(13.2, 17.6))
    p.quadTo(QPointF(10.2, 20.6), QPointF(7.6, 26.5))
    p.closeSubpath()
    return p


def _hand_path() -> QPainterPath:
    p = QPainterPath()
    p.addRoundedRect(QRectF(10.5, 2.5, 5.2, 15), 2.6, 2.6)          # indicador
    p.addRoundedRect(QRectF(15.2, 9.8, 4.6, 9), 2.3, 2.3)
    p.addRoundedRect(QRectF(19.3, 10.8, 4.4, 8.5), 2.2, 2.2)
    p.addRoundedRect(QRectF(23.2, 12.2, 4.0, 8), 2.0, 2.0)
    p.addRoundedRect(QRectF(9.0, 14.5, 18.2, 14.5), 6, 6)           # palma
    thumb = QPainterPath()
    thumb.addRoundedRect(QRectF(-2.2, -2.4, 9.5, 4.8), 2.4, 2.4)
    from PySide6.QtGui import QTransform
    p.addPath(QTransform().translate(8.5, 19).rotate(-35).map(thumb))
    return p.simplified()


def _dbl(angle: float) -> QPainterPath:
    """Seta dupla (redimensionar) girada em graus."""
    from PySide6.QtGui import QTransform
    p = QPainterPath()
    p.moveTo(16, 3)
    p.lineTo(22.5, 10)
    p.lineTo(18.2, 10)
    p.lineTo(18.2, 22)
    p.lineTo(22.5, 22)
    p.lineTo(16, 29)
    p.lineTo(9.5, 22)
    p.lineTo(13.8, 22)
    p.lineTo(13.8, 10)
    p.lineTo(9.5, 10)
    p.closeSubpath()
    return QTransform().translate(16, 16).rotate(angle).translate(-16, -16).map(p)


def _shape(kind: str) -> QPainterPath:
    if kind in ("arrow", "busy", "help"):
        return _arrow_path()
    if kind == "hand":
        return _hand_path()
    if kind == "ns":
        return _dbl(0)
    if kind == "we":
        return _dbl(90)
    if kind == "nwse":
        return _dbl(-45)
    if kind == "nesw":
        return _dbl(45)
    if kind == "up":
        p = QPainterPath(QPointF(16, 3))
        p.lineTo(24, 13)
        p.lineTo(18.4, 13)
        p.lineTo(18.4, 29)
        p.lineTo(13.6, 29)
        p.lineTo(13.6, 13)
        p.lineTo(8, 13)
        p.closeSubpath()
        return p
    if kind == "move":
        p = QPainterPath()
        p.addPath(_dbl(0))
        p.addPath(_dbl(90))
        return p.simplified()
    if kind == "pen":
        from PySide6.QtGui import QTransform
        p = QPainterPath()
        p.addRoundedRect(QRectF(-3.2, -13, 6.4, 22), 2, 2)
        tip = QPainterPath(QPointF(-3.2, 9))
        tip.lineTo(3.2, 9)
        tip.lineTo(0, 15)
        tip.closeSubpath()
        p.addPath(tip)
        return QTransform().translate(17, 15).rotate(45).map(p.simplified())
    return QPainterPath()


def _pixel_sword(p: QPainter, s: float, fill: QColor, line: QColor) -> None:
    """Espada em pixel art (desenho proprio), ponta no canto superior esquerdo."""
    blade = [(1, 1), (2, 1), (1, 2), (2, 2), (3, 2), (2, 3), (3, 3), (4, 3), (3, 4), (4, 4), (5, 4), (4, 5),
             (5, 5), (6, 5), (5, 6), (6, 6), (7, 6), (6, 7), (7, 7), (8, 7), (7, 8), (8, 8), (9, 8)]
    guard = [(9, 10), (10, 9), (11, 9), (9, 11), (10, 12), (12, 10)]
    grip = [(10, 10), (11, 11), (12, 12)]
    pommel = [(13, 13)]
    u = s / 16.0

    def px(cells, col):
        p.setBrush(col)
        for x, y in cells:
            p.drawRect(QRectF(x * u, y * u, u, u))
    p.setPen(Qt.NoPen)
    edge = []
    for x, y in blade + guard + grip + pommel:
        edge += [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
    allc = set(blade + guard + grip + pommel)
    px([c for c in set(edge) if c not in allc and c[0] >= 0 and c[1] >= 0], line)
    px(blade, fill)
    px([(x, y) for x, y in blade if x > y], fill.lighter(135))
    px(guard, QColor("#6B4A2B"))
    px(grip, QColor("#3E2A1A"))
    px(pommel, QColor("#9EE7F2"))


def render(pack: str, role: str, size: int) -> QImage:
    name, _desc, fill, line, accent, style = PACKS[pack]
    kind = ROLES[role][0]
    img = QImage(size, size, QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    k = size / 32.0
    p.scale(k, k)
    f, ln, ac = QColor(fill), QColor(line), QColor(accent)
    if style == "pixel" and kind in ("arrow", "busy", "help"):
        p.resetTransform()
        _pixel_sword(p, size * 0.9, f, ln)
        p.scale(k, k)
        if kind == "busy":
            p.setPen(QPen(ac, 2.6, Qt.SolidLine, Qt.RoundCap))
            p.drawArc(QRectF(19, 19, 10, 10), 90 * 16, -270 * 16)
        p.end()
        return img
    if style == "pixel":  # resto do pacote espada: formas limpas em tons da espada
        f, ln = QColor("#1B1B1B"), QColor("#9EE7F2")
    stroke = 1.9
    if kind == "ibeam":
        for w, c in ((4.2, ln), (2.0, f)):
            p.setPen(QPen(c, w, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(QPointF(16, 6), QPointF(16, 26))
            p.drawLine(QPointF(12, 5), QPointF(20, 5))
            p.drawLine(QPointF(12, 27), QPointF(20, 27))
        p.end()
        return img
    if kind == "wait":
        p.setPen(QPen(QColor(ac.red(), ac.green(), ac.blue(), 60), 3.6))
        p.drawEllipse(QPointF(16, 16), 9.5, 9.5)
        p.setPen(QPen(ac, 3.6, Qt.SolidLine, Qt.RoundCap))
        p.drawArc(QRectF(6.5, 6.5, 19, 19), 90 * 16, -250 * 16)
        p.end()
        return img
    if kind == "no":
        p.setPen(QPen(QColor("#FFFFFF"), 2))
        p.setBrush(QColor("#E5484D"))
        p.drawEllipse(QPointF(16, 16), 11, 11)
        p.setPen(QPen(QColor("#FFFFFF"), 3.2, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(9.5, 16), QPointF(22.5, 16))
        p.end()
        return img
    if kind == "cross":
        for w, c in ((3.8, ln), (1.8, f)):
            p.setPen(QPen(c, w, Qt.SolidLine, Qt.RoundCap))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(16, 16), 7.5, 7.5)
            for a, b in (((16, 3), (16, 10)), ((16, 22), (16, 29)), ((3, 16), (10, 16)), ((22, 16), (29, 16))):
                p.drawLine(QPointF(*a), QPointF(*b))
        p.setPen(Qt.NoPen)
        p.setBrush(ln)
        p.drawEllipse(QPointF(16, 16), 1.6, 1.6)
        p.end()
        return img
    path = _shape(kind)
    if style == "neon":
        for w, a in ((6, 40), (4, 70)):
            p.setPen(QPen(QColor(ln.red(), ln.green(), ln.blue(), a), w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.drawPath(path)
    else:  # sombra suave
        p.save()
        p.translate(0.6, 1.1)
        p.setPen(QPen(QColor(0, 0, 0, 60), stroke + 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(QColor(0, 0, 0, 60))
        p.drawPath(path)
        p.restore()
    p.setPen(QPen(ln, stroke, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    if style == "cute":
        g = QLinearGradient(0, 0, 0, 30)
        g.setColorAt(0, f.lighter(112))
        g.setColorAt(1, f)
        p.setBrush(g)
    else:
        p.setBrush(f)
    p.drawPath(path)
    if style == "cute" and kind == "arrow":  # coracaozinho
        h = QPainterPath()
        cx, cy, r = 11.5, 14, 2.1
        h.moveTo(cx, cy + r * 1.6)
        h.cubicTo(QPointF(cx - r * 2.4, cy), QPointF(cx - r, cy - r * 1.6), QPointF(cx, cy - r * 0.4))
        h.cubicTo(QPointF(cx + r, cy - r * 1.6), QPointF(cx + r * 2.4, cy), QPointF(cx, cy + r * 1.6))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#FFFFFF"))
        p.drawPath(h)
    if kind == "busy":
        p.setPen(QPen(ac, 2.6, Qt.SolidLine, Qt.RoundCap))
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(19, 19, 10, 10), 90 * 16, -270 * 16)
    if kind == "help":
        fnt = QFont("Segoe UI")
        fnt.setPixelSize(12)
        fnt.setBold(True)
        p.setFont(fnt)
        p.setPen(QPen(ln, 1))
        p.drawText(QRectF(18, 14, 13, 16), Qt.AlignCenter, "?")
    p.end()
    return img


def write_cur(path: Path, pack: str, role: str, base: int) -> None:
    """Arquivo .cur com imagens PNG (Windows Vista+) em varios tamanhos."""
    hx, hy = ROLES[role][1]
    sizes = sorted({base, int(base * 1.5), base * 2})
    blobs = []
    for s in sizes:
        ba = QByteArray()
        buf = QBuffer(ba)
        buf.open(QIODevice.WriteOnly)
        render(pack, role, s).save(buf, "PNG")
        blobs.append((s, bytes(ba)))
    head = struct.pack("<HHH", 0, 2, len(blobs))
    off = 6 + 16 * len(blobs)
    entries = b""
    data = b""
    for s, png in blobs:
        k = s / 32.0
        entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, int(hx * k), int(hy * k), len(png), off)
        off += len(png)
        data += png
    path.write_bytes(head + entries + data)


def preview_cursor(pack: str, role: str = "Arrow", size: int = 32) -> QCursor:
    hx, hy = ROLES[role][1]
    k = size / 32.0
    return QCursor(QPixmap.fromImage(render(pack, role, size)), int(hx * k), int(hy * k))


# ============================================================ Windows
REG_PATH = r"Control Panel\Cursors"


def _notify() -> None:
    if sys.platform == "win32":
        ctypes.windll.user32.SystemParametersInfoW(0x0057, 0, None, 0x01 | 0x02)  # SPI_SETCURSORS


def read_current() -> dict:
    out = {}
    if sys.platform != "win32":
        return out
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH) as k:
            for name in list(ROLES) + ["", "CursorBaseSize", "Scheme Source"]:
                try:
                    out[name] = winreg.QueryValueEx(k, name)
                except OSError:
                    pass
    except OSError as exc:
        log.warning("Lendo cursores: %s", exc)
    return {n: [v[0], v[1]] for n, v in out.items()}


def apply_pack(pack: str, size_key: str, folder: Path) -> None:
    import winreg
    base = SIZES.get(size_key, SIZES["normal"])[1]
    dest = folder / pack
    dest.mkdir(parents=True, exist_ok=True)
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE) as k:
        for role in ROLES:
            f = dest / f"{role}_{base}.cur"
            write_cur(f, pack, role, base)
            winreg.SetValueEx(k, role, 0, winreg.REG_EXPAND_SZ, str(f))
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, f"SouzaPaper {PACKS[pack][0]}")
        winreg.SetValueEx(k, "CursorBaseSize", 0, winreg.REG_DWORD, base)
    _notify()


def restore(backup: dict) -> None:
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE) as k:
        for role in ROLES:
            val, typ = backup.get(role, ["", winreg.REG_EXPAND_SZ])
            winreg.SetValueEx(k, role, 0, typ, val)
        val, typ = backup.get("", ["Windows Default", winreg.REG_SZ])
        winreg.SetValueEx(k, "", 0, typ, val)
        if "CursorBaseSize" in backup:
            winreg.SetValueEx(k, "CursorBaseSize", 0, backup["CursorBaseSize"][1], backup["CursorBaseSize"][0])
        else:
            try:
                winreg.DeleteValue(k, "CursorBaseSize")
            except OSError:
                pass
    _notify()


# ============================================================ interface
class PackCard(QPushButton):
    def __init__(self, key: str):
        super().__init__()
        self.key = key
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(112)
        self.setMinimumWidth(170)
        self.setStyleSheet("QPushButton { background: transparent; border: none; }")
        self.icons = [QPixmap.fromImage(render(key, r, 64)) for r in ("Arrow", "Hand", "IBeam", "Wait")]

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        p.setPen(QPen(QColor(v3.ACCENT), 2) if self.isChecked() else Qt.NoPen)
        p.setBrush(QColor(v3.SURFACE_HI))
        p.drawRoundedRect(r, 16, 16)
        bg = QRectF(r.x() + 8, r.y() + 8, r.width() - 16, 56)
        g = QLinearGradient(bg.topLeft(), bg.bottomRight())
        g.setColorAt(0, QColor("#8FB8F0"))
        g.setColorAt(1, QColor("#1B3E86"))
        p.setPen(Qt.NoPen)
        p.setBrush(g)
        p.drawRoundedRect(bg, 11, 11)
        n = len(self.icons)
        step = bg.width() / n
        for i, pm in enumerate(self.icons):
            p.drawPixmap(QRectF(bg.x() + i * step + step / 2 - 18, bg.y() + 10, 36, 36), pm, QRectF(pm.rect()))
        p.setPen(QColor("#EEF1F8"))
        f = QFont(self.font())
        f.setPixelSize(14)
        f.setBold(True)
        p.setFont(f)
        p.drawText(QRectF(r.x() + 12, bg.bottom() + 6, r.width() - 20, 20), Qt.AlignLeft | Qt.AlignVCenter,
                   PACKS[self.key][0])
        f.setPixelSize(11)
        f.setBold(False)
        p.setFont(f)
        p.setPen(QColor(v3.MUTED))
        p.drawText(QRectF(r.x() + 12, bg.bottom() + 24, r.width() - 20, 18), Qt.AlignLeft | Qt.AlignVCenter,
                   PACKS[self.key][1])
        p.end()


class CursorStage(QWidget):
    """Area de teste: passe o mouse e veja o cursor; mostra todos os cursores do pacote."""

    def __init__(self):
        super().__init__()
        self.pack = "clean_white"
        self.size = 32
        self.icons = []
        self.setMinimumHeight(300)
        self.setMouseTracking(True)

    def set_pack(self, pack: str, size: int) -> None:
        self.pack, self.size = pack, size
        self.icons = [(r, QPixmap.fromImage(render(pack, r, 96))) for r in SHOW]
        self.setCursor(preview_cursor(pack, "Arrow", size))
        self.update()

    def mouseMoveEvent(self, e) -> None:
        y = e.position().y()
        cells = self._cells()
        for role, rc in cells:
            if rc.contains(e.position()):
                self.setCursor(preview_cursor(self.pack, role, self.size))
                return
        if y >= 0:
            self.setCursor(preview_cursor(self.pack, "Arrow", self.size))

    def _cells(self) -> list:
        r = QRectF(self.rect()).adjusted(16, 70, -16, -16)
        cols = 6
        cw = r.width() / cols
        ch = min(110.0, r.height() / 2)
        return [(role, QRectF(r.x() + (i % cols) * cw + 4, r.y() + (i // cols) * ch + 4, cw - 8, ch - 8))
                for i, role in enumerate(SHOW)]

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect())
        g = QLinearGradient(r.topLeft(), r.bottomRight())
        g.setColorAt(0, QColor("#9CC3F5"))
        g.setColorAt(0.55, QColor("#2F6FE0"))
        g.setColorAt(1, QColor("#0B2350"))
        clip = QPainterPath()
        clip.addRoundedRect(r, 18, 18)
        p.fillPath(clip, g)
        p.setPen(QColor(255, 255, 255, 230))
        f = QFont(self.font())
        f.setPixelSize(13)
        f.setBold(True)
        p.setFont(f)
        p.drawText(QRectF(r.x() + 20, r.y() + 16, r.width() - 40, 22), Qt.AlignLeft,
                   "Passe o mouse por aqui para testar · cada quadrado mostra um cursor")
        names = {"Arrow": "Normal", "Hand": "Link", "IBeam": "Texto", "Wait": "Ocupado", "AppStarting": "Carregando",
                 "No": "Bloqueado", "Help": "Ajuda", "SizeAll": "Mover", "SizeWE": "Largura",
                 "SizeNWSE": "Diagonal", "Crosshair": "Precisão", "NWPen": "Caneta"}
        f.setPixelSize(11)
        p.setFont(f)
        icons = dict(self.icons)
        for role, rc in self._cells():
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, 28))
            p.drawRoundedRect(rc, 14, 14)
            pm = icons.get(role)
            if pm:
                s = min(52.0, rc.height() - 30)
                p.drawPixmap(QRectF(rc.center().x() - s / 2, rc.y() + 10, s, s), pm, QRectF(pm.rect()))
            p.setPen(QColor(255, 255, 255, 220))
            p.drawText(QRectF(rc.x(), rc.bottom() - 24, rc.width(), 18), Qt.AlignCenter, names.get(role, role))
        p.end()


class MousePage(QWidget):
    applied = Signal()

    def __init__(self, main, folder: Path):
        super().__init__()
        self.main = main
        self.folder = Path(folder)
        cfg = main.config.data.setdefault("cursor", {"pack": "clean_white", "size": "normal", "active": "",
                                                      "backup": None})
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(16)

        left = QFrame(objectName="card")
        left.setFixedWidth(420)
        lv = QVBoxLayout(left)
        lv.setContentsMargins(16, 18, 16, 16)
        lv.setSpacing(10)
        t = QLabel("Estilos de cursor")
        t.setStyleSheet("font-size: 20px; font-weight: 800; background: transparent;")
        lv.addWidget(t)
        grid = QGridLayout()
        grid.setSpacing(8)
        grp = QButtonGroup(self)
        self.cards = {}
        for i, key in enumerate(PACKS):
            c = PackCard(key)
            c.setChecked(cfg["pack"] == key)
            c.clicked.connect(lambda _c=False, k=key: self._pick(k))
            grp.addButton(c)
            grid.addWidget(c, i // 2, i % 2)
            self.cards[key] = c
        lv.addLayout(grid)
        lv.addStretch(1)
        root.addWidget(left)

        right = QFrame(objectName="card")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(18, 18, 18, 16)
        rv.setSpacing(12)
        self.title = QLabel("")
        self.title.setStyleSheet("font-size: 20px; font-weight: 800; background: transparent;")
        rv.addWidget(self.title)
        self.stage = CursorStage()
        rv.addWidget(self.stage, 1)
        row = QHBoxLayout()
        row.setSpacing(6)
        lbl = QLabel("Tamanho")
        lbl.setStyleSheet("background: transparent; font-weight: 600;")
        row.addWidget(lbl)
        sgrp = QButtonGroup(self)
        self.size_btns = {}
        for key, (label, _px) in SIZES.items():
            b = QPushButton(label, checkable=True)
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(34)
            b.setStyleSheet("QPushButton { border-radius: 17px; padding: 0 14px; font-size: 12px; }"
                            "QPushButton:checked { background: #EEF1F8; color: #0E1120; }")
            b.setChecked(cfg["size"] == key)
            b.clicked.connect(lambda _c=False, k=key: self._size(k))
            sgrp.addButton(b)
            row.addWidget(b)
            self.size_btns[key] = b
        row.addStretch(1)
        self.reset_btn = QPushButton("Voltar ao padrão do Windows")
        self.reset_btn.setFixedHeight(44)
        self.reset_btn.clicked.connect(self.reset)
        row.addWidget(self.reset_btn)
        self.apply_btn = QPushButton("  Aplicar cursor", objectName="primary")
        self.apply_btn.setIcon(QIcon(v3.icon_pixmap("sparkle", "#FFFFFF", 16)))
        self.apply_btn.setFixedHeight(48)
        self.apply_btn.setMinimumWidth(190)
        self.apply_btn.setCursor(Qt.PointingHandCursor)
        self.apply_btn.setStyleSheet("QPushButton#primary { border-radius: 24px; font-size: 14px; }")
        self.apply_btn.clicked.connect(self.apply)
        row.addWidget(self.apply_btn)
        rv.addLayout(row)
        self.status = QLabel("", objectName="muted", wordWrap=True)
        self.status.setStyleSheet("font-size: 12px; background: transparent;")
        rv.addWidget(self.status)
        root.addWidget(right, 1)
        self._refresh()

    @property
    def cfg(self) -> dict:
        return self.main.config.data["cursor"]

    def _refresh(self) -> None:
        pack = self.cfg["pack"]
        self.title.setText(f"{PACKS[pack][0]}" + ("  ·  em uso" if self.cfg.get("active") == pack else ""))
        self.stage.set_pack(pack, SIZES[self.cfg["size"]][1])
        self.reset_btn.setVisible(bool(self.cfg.get("active")))

    def _pick(self, key: str) -> None:
        self.cfg["pack"] = key
        self.main.config.save()
        self._refresh()

    def _size(self, key: str) -> None:
        self.cfg["size"] = key
        self.main.config.save()
        self._refresh()

    def apply(self) -> None:
        if sys.platform != "win32":
            self.status.setText("Só funciona no Windows.")
            return
        try:
            if not self.cfg.get("backup"):
                self.cfg["backup"] = read_current()
            apply_pack(self.cfg["pack"], self.cfg["size"], self.folder)
        except OSError as exc:
            self.status.setText(f"Não consegui trocar o cursor: {exc}")
            self.main.sounds.play("error")
            return
        self.cfg["active"] = self.cfg["pack"]
        self.main.config.save()
        self.status.setText("Cursor aplicado no Windows inteiro. Para desfazer: \"Voltar ao padrão do Windows\".")
        self.main.sounds.play("success")
        self._refresh()

    def reset(self) -> None:
        if sys.platform != "win32":
            return
        try:
            restore(self.cfg.get("backup") or {})
        except OSError as exc:
            self.status.setText(f"Não consegui restaurar: {exc}")
            return
        self.cfg["active"] = ""
        self.cfg["backup"] = None
        self.main.config.save()
        self.status.setText("Cursor do Windows restaurado.")
        self._refresh()


__all__ = ["MousePage", "math"]
