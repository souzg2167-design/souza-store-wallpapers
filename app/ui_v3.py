"""Visual 3.0 do SouzaPaper: barra lateral larga, destaque com carrossel, cartoes de wallpaper e categorias.

Estilo sobrio: superficies grafite, uma unica cor de destaque (escolhida pelo usuario), sombras discretas,
sem brilhos neon nem gradientes coloridos.
"""
from __future__ import annotations


from PySide6.QtCore import (QEasingCurve, QPointF, QRectF, QSize, Qt, QTimer,
                            QVariantAnimation, Signal)
from PySide6.QtGui import (QColor, QFont, QLinearGradient, QPainter, QPainterPath,
                           QPen, QPixmap)
from PySide6.QtWidgets import (QFrame, QGraphicsDropShadowEffect, QGridLayout, QHBoxLayout,
                               QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget)

ACCENT = QColor("#E5484D")
BG = QColor("#0B0B0E")
SURFACE = QColor("#141418")
SURFACE_HI = QColor("#1B1B21")
LINE = QColor(255, 255, 255, 18)
TEXT = QColor("#EDEDF0")
MUTED = QColor("#8B8D98")

CATEGORIES = ["Anime", "Games", "Carros", "Natureza", "Abstrato", "Minimalista", "Cidades", "Outros"]


def set_accent(color: str) -> None:
    ACCENT.setNamedColor(color)


def _a(c: QColor, alpha: int) -> QColor:
    c = QColor(c)
    c.setAlpha(max(0, min(255, alpha)))
    return c


def _font(w: QWidget, pt: float, bold: bool = False) -> QFont:
    f = QFont(w.font())
    f.setPointSizeF(pt)
    f.setBold(bold)
    return f


def _cover(p: QPainter, pix: QPixmap, r: QRectF, zoom: float = 1.0, pan: QPointF = QPointF(0, 0)) -> None:
    if pix is None or pix.isNull():
        g = QLinearGradient(r.topLeft(), r.bottomRight())
        g.setColorAt(0, SURFACE_HI)
        g.setColorAt(1, SURFACE)
        p.fillRect(r, g)
        return
    s = max(r.width() / pix.width(), r.height() / pix.height()) * zoom
    w, h = pix.width() * s, pix.height() * s
    x = r.center().x() - w / 2 + pan.x() * (w - r.width()) / 2
    y = r.center().y() - h / 2 + pan.y() * (h - r.height()) / 2
    p.drawPixmap(QRectF(x, y, w, h), pix, QRectF(pix.rect()))


_PIX_CACHE: dict = {}


def load_pix(path) -> QPixmap | None:
    if not path:
        return None
    key = str(path)
    pm = _PIX_CACHE.get(key)
    if pm is None:
        pm = QPixmap(key)
        if pm.isNull():
            return None
        if len(_PIX_CACHE) > 400:
            _PIX_CACHE.clear()
        _PIX_CACHE[key] = pm
    return pm


# ======================= icones de traco (sem emoji) =======================
def draw_icon(p: QPainter, name: str, r: QRectF, color: QColor, width: float = 1.7) -> None:
    p.save()
    p.translate(r.topLeft())
    s = r.width() / 24.0
    p.scale(s, s)
    pen = QPen(color, width / s if s else width)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    path = QPainterPath()
    if name == "home":
        path.moveTo(3, 10.5)
        path.lineTo(12, 3)
        path.lineTo(21, 10.5)
        path.lineTo(21, 20)
        path.lineTo(15, 20)
        path.lineTo(15, 14)
        path.lineTo(9, 14)
        path.lineTo(9, 20)
        path.lineTo(3, 20)
        path.closeSubpath()
    elif name == "explore":
        path.addEllipse(QPointF(11, 11), 7, 7)
        path.moveTo(16.5, 16.5)
        path.lineTo(21, 21)
    elif name == "grid":
        for x, y in ((3, 3), (14, 3), (3, 14), (14, 14)):
            path.addRoundedRect(QRectF(x, y, 7, 7), 2, 2)
    elif name == "heart":
        path.moveTo(12, 20)
        path.cubicTo(4, 15, 3, 11, 3, 8.5)
        path.cubicTo(3, 5.5, 5.5, 3.5, 8, 3.5)
        path.cubicTo(10, 3.5, 11.3, 4.8, 12, 6)
        path.cubicTo(12.7, 4.8, 14, 3.5, 16, 3.5)
        path.cubicTo(18.5, 3.5, 21, 5.5, 21, 8.5)
        path.cubicTo(21, 11, 20, 15, 12, 20)
    elif name == "download":
        path.moveTo(12, 4)
        path.lineTo(12, 15)
        path.moveTo(7, 10.5)
        path.lineTo(12, 15.5)
        path.lineTo(17, 10.5)
        path.moveTo(5, 20)
        path.lineTo(19, 20)
    elif name == "monitor":
        path.addRoundedRect(QRectF(2.5, 4, 19, 12.5), 2, 2)
        path.moveTo(8, 20.5)
        path.lineTo(16, 20.5)
        path.moveTo(12, 16.5)
        path.lineTo(12, 20.5)
    elif name == "gear":
        path.addEllipse(QPointF(12, 12), 3.2, 3.2)
        path.addEllipse(QPointF(12, 12), 8, 8)
        for i in range(8):
            import math
            a = i * math.pi / 4
            path.moveTo(12 + 8 * math.cos(a), 12 + 8 * math.sin(a))
            path.lineTo(12 + 10.3 * math.cos(a), 12 + 10.3 * math.sin(a))
    elif name == "arrow":
        path.moveTo(5, 12)
        path.lineTo(19, 12)
        path.moveTo(13, 6)
        path.lineTo(19, 12)
        path.lineTo(13, 18)
    elif name in ("left", "right"):
        if name == "left":
            path.moveTo(15, 6)
            path.lineTo(9, 12)
            path.lineTo(15, 18)
        else:
            path.moveTo(9, 6)
            path.lineTo(15, 12)
            path.lineTo(9, 18)
    elif name == "play":
        p.setBrush(color)
        path.moveTo(8, 5)
        path.lineTo(19, 12)
        path.lineTo(8, 19)
        path.closeSubpath()
    elif name == "pause":
        p.setBrush(color)
        path.addRoundedRect(QRectF(6.5, 5, 3.5, 14), 1, 1)
        path.addRoundedRect(QRectF(14, 5, 3.5, 14), 1, 1)
    p.drawPath(path)
    p.restore()


class _HoverMixin:
    def _init_hover(self, ms: int = 160) -> None:
        self.hv = 0.0
        self._anim = QVariantAnimation(self, duration=ms, easingCurve=QEasingCurve.OutCubic)
        self._anim.valueChanged.connect(self._hv)

    def _hv(self, v) -> None:
        self.hv = float(v)
        self.update()

    def _hover(self, on: bool) -> None:
        self._anim.stop()
        self._anim.setStartValue(self.hv)
        self._anim.setEndValue(1.0 if on else 0.0)
        self._anim.start()

    def enterEvent(self, e) -> None:
        self._hover(True)
        super().enterEvent(e)

    def leaveEvent(self, e) -> None:
        self._hover(False)
        super().leaveEvent(e)


# ======================= botoes =======================
class AccentButton(QPushButton, _HoverMixin):
    """Botao solido na cor de destaque; sem brilho, so um leve realce no topo e sombra curta."""

    def __init__(self, text: str, icon: str = "", pill: bool = True, ghost: bool = False, parent=None):
        super().__init__(text, parent)
        self.icon_name, self.pill, self.ghost = icon, pill, ghost
        self.setCursor(Qt.PointingHandCursor)
        self.setFont(_font(self, 10, True))
        self.setStyleSheet("QPushButton { background: transparent; border: none; }")
        self._init_hover()
        if not ghost:
            fx = QGraphicsDropShadowEffect(self)
            fx.setBlurRadius(18)
            fx.setOffset(0, 4)
            fx.setColor(QColor(0, 0, 0, 120))
            self.setGraphicsEffect(fx)

    def sizeHint(self) -> QSize:
        fm = self.fontMetrics()
        w = fm.horizontalAdvance(self.text()) + 44 + (26 if self.icon_name else 0)
        return QSize(w, 42)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1 + (1 if self.isDown() else 0), -1, -2)
        rad = r.height() / 2 if self.pill else 10
        path = QPainterPath()
        path.addRoundedRect(r, rad, rad)
        if self.ghost:
            p.fillPath(path, QColor(255, 255, 255, 14 + int(14 * self.hv)))
            p.setPen(QPen(QColor(255, 255, 255, 30 + int(30 * self.hv)), 1))
            p.drawPath(path)
            fg = TEXT
        else:
            c = QColor(ACCENT).lighter(100 + int(10 * self.hv))
            p.fillPath(path, c)
            p.setPen(QPen(QColor(255, 255, 255, 40), 1))
            p.drawLine(QPointF(r.left() + rad, r.top() + 0.5), QPointF(r.right() - rad, r.top() + 0.5))
            fg = QColor("#0B0B0E") if ACCENT.lightness() > 190 else QColor("white")
        p.setFont(self.font())
        fm = self.fontMetrics()
        tw = fm.horizontalAdvance(self.text())
        total = tw + (24 if self.icon_name else 0)
        x = r.center().x() - total / 2
        if self.icon_name:
            draw_icon(p, self.icon_name, QRectF(x, r.center().y() - 8, 16, 16), fg, 2.0)
            x += 24
        p.setPen(fg)
        p.drawText(QRectF(x, r.top(), tw + 2, r.height()), Qt.AlignVCenter | Qt.AlignLeft, self.text())


class IconButton(QPushButton, _HoverMixin):
    def __init__(self, icon: str, tip: str = "", parent=None):
        super().__init__(parent)
        self.icon_name = icon
        self.setToolTip(tip)
        self.setFixedSize(42, 42)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("QPushButton { background: transparent; border: none; }")
        self._init_hover()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(r, 12, 12)
        p.fillPath(path, SURFACE.lighter(100 + int(25 * self.hv)))
        p.setPen(QPen(LINE, 1))
        p.drawPath(path)
        draw_icon(p, self.icon_name, QRectF(r.center().x() - 9, r.center().y() - 9, 18, 18), TEXT)


# ======================= barra lateral =======================
class NavItem(QPushButton, _HoverMixin):
    def __init__(self, icon: str, text: str, parent=None):
        super().__init__(text, parent)
        self.icon_name = icon
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(46)
        self.setObjectName("nav")  # para os sons
        self.setFont(_font(self, 10.5, False))
        self.setStyleSheet("QPushButton { background: transparent; border: none; }")
        self._init_hover()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0, 2, 0, -2)
        path = QPainterPath()
        path.addRoundedRect(r, 11, 11)
        on = self.isChecked()
        if on:
            p.fillPath(path, _a(ACCENT, 38))
            p.setPen(Qt.NoPen)
            p.setBrush(ACCENT)
            p.drawRoundedRect(QRectF(r.left(), r.top() + 11, 3, r.height() - 22), 1.5, 1.5)
        elif self.hv > 0:
            p.fillPath(path, QColor(255, 255, 255, int(10 * self.hv)))
        fg = TEXT if on else QColor(MUTED).lighter(100 + int(40 * self.hv))
        draw_icon(p, self.icon_name, QRectF(r.left() + 16, r.center().y() - 10, 20, 20), fg)
        f = _font(self, 10.5, on)
        p.setFont(f)
        p.setPen(fg)
        p.drawText(r.adjusted(52, 0, -8, 0), Qt.AlignVCenter | Qt.AlignLeft, self.text())


class Sidebar(QFrame):
    navigate = Signal(int)

    def __init__(self, logo: QPixmap, items: list, promo_cb, parent=None):
        super().__init__(parent)
        self.setFixedWidth(236)
        self.setObjectName("sidebar3")
        v = QVBoxLayout(self)
        v.setContentsMargins(16, 22, 16, 18)
        v.setSpacing(4)
        brand = QHBoxLayout()
        brand.setSpacing(12)
        lg = QLabel()
        if logo and not logo.isNull():
            lg.setPixmap(logo.scaled(38, 38, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        brand.addWidget(lg)
        t = QLabel("<div style='font-size:15px;font-weight:900;letter-spacing:.5px'>SOUZA PAPER</div>"
                   "<div style='font-size:9px;font-weight:700;letter-spacing:2px;color:#8B8D98'>WALLPAPERS</div>")
        brand.addWidget(t, 1)
        v.addLayout(brand)
        v.addSpacing(26)
        self.items = []
        for i, (icon, text) in enumerate(items):
            b = NavItem(icon, text)
            b.clicked.connect(lambda _=False, i=i: self.select(i, emit=True))
            v.addWidget(b)
            self.items.append(b)
        v.addStretch(1)
        self.promo = PromoCard(promo_cb)
        v.addWidget(self.promo)
        self.select(0)

    def select(self, i: int, emit: bool = False) -> None:
        for j, b in enumerate(self.items):
            b.setChecked(j == i)
        if emit:
            self.navigate.emit(i)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#0E0E12"))
        p.setPen(QPen(LINE, 1))
        p.drawLine(self.width() - 1, 0, self.width() - 1, self.height())


class PromoCard(QFrame):
    def __init__(self, about_cb, parent=None):
        super().__init__(parent)
        self.setFixedHeight(150)
        self.pix = None
        v = QVBoxLayout(self)
        v.setContentsMargins(16, 16, 16, 16)
        lbl = QLabel("Transforme seu desktop com wallpapers animados — leves de verdade.")
        lbl.setWordWrap(True)
        lbl.setStyleSheet("font-size:12.5px; color:#EDEDF0; background:transparent;")
        v.addWidget(lbl)
        v.addStretch(1)
        b = AccentButton("Sobre o App", "arrow", ghost=True)
        b.clicked.connect(about_cb)
        row = QHBoxLayout()
        row.addWidget(b)
        row.addStretch(1)
        v.addLayout(row)

    def set_image(self, path) -> None:
        self.pix = load_pix(path)
        self.update()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(r, 14, 14)
        p.setClipPath(path)
        p.fillRect(r, SURFACE)
        if self.pix:
            p.setOpacity(0.55)
            _cover(p, self.pix, QRectF(r.left(), r.top() + r.height() * 0.35, r.width(), r.height() * 0.65))
            p.setOpacity(1)
        g = QLinearGradient(r.topLeft(), r.bottomLeft())
        g.setColorAt(0, SURFACE)
        g.setColorAt(0.45, _a(SURFACE, 230))
        g.setColorAt(1, _a(SURFACE, 40))
        p.fillRect(r, g)
        p.setClipping(False)
        p.setPen(QPen(LINE, 1))
        p.drawPath(path)


# ======================= destaque (banner com carrossel) =======================
class HeroBanner(QWidget):
    explore = Signal()
    apply_item = Signal(str)

    HOLD = 6000

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(250)
        self.setMaximumHeight(300)
        self.items = []      # [(thumb_path, title, key)]
        self.idx = 0
        self.fade = 0.0
        self.prev = None
        self.t = 0.0
        self.tick = QTimer(self, interval=40)
        self.tick.timeout.connect(self._step)
        self.cta = AccentButton("Explorar agora", "play", parent=self)
        self.cta.clicked.connect(self.explore)
        self.apply_btn = AccentButton("Aplicar este", ghost=True, parent=self)
        self.apply_btn.clicked.connect(lambda: self.items and self.apply_item.emit(self.items[self.idx][2]))
        self.left = IconButton("left", "Anterior", self)
        self.right = IconButton("right", "Próximo", self)
        self.left.clicked.connect(lambda: self.go(-1))
        self.right.clicked.connect(lambda: self.go(1))
        self.title = "Seu próximo"
        self.title2 = ("wallpaper", " favorito.")
        self.sub = "Wallpapers animados em 4K, leves de verdade.\nPausam sozinhos quando você abre um jogo."

    def set_items(self, items: list) -> None:
        if [i[2] for i in items] == [i[2] for i in self.items]:
            return
        self.items = items
        self.idx = min(self.idx, max(len(items) - 1, 0))
        self.update()

    def go(self, step: int) -> None:
        if len(self.items) < 2:
            return
        self.prev = self.idx
        self.idx = (self.idx + step) % len(self.items)
        self.fade, self.t = 1.0, 0.0

    def showEvent(self, e) -> None:
        self.tick.start()
        super().showEvent(e)

    def hideEvent(self, e) -> None:
        self.tick.stop()
        super().hideEvent(e)

    def _step(self) -> None:
        if not self.items:
            return
        self.t += 40 / self.HOLD
        if self.fade > 0:
            self.fade = max(0.0, self.fade - 40 / 700)
        if self.t >= 1:
            self.go(1)
        self.update()

    def resizeEvent(self, e) -> None:
        h = self.height()
        self.cta.setGeometry(40, h - 86, self.cta.sizeHint().width(), 44)
        self.apply_btn.setGeometry(40 + self.cta.sizeHint().width() + 12, h - 86, self.apply_btn.sizeHint().width(), 44)
        self.left.move(self.width() - 108, h - 62)
        self.right.move(self.width() - 60, h - 62)
        super().resizeEvent(e)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(r, 18, 18)
        p.setClipPath(path)
        p.fillRect(r, SURFACE)
        art = QRectF(r.left() + r.width() * 0.30, r.top(), r.width() * 0.70, r.height())
        p.save()
        p.setClipRect(art, Qt.IntersectClip)
        if self.items:
            z = 1.04 + 0.05 * self.t
            if self.fade > 0 and self.prev is not None:
                _cover(p, load_pix(self.items[self.prev][0]), art, 1.09)
                p.setOpacity(1 - self.fade)
            _cover(p, load_pix(self.items[self.idx][0]), art, z, QPointF(0.3 * self.t, 0))
            p.setOpacity(1)
        p.restore()
        fade = QLinearGradient(QPointF(art.left(), 0), QPointF(art.left() + art.width() * 0.45, 0))
        fade.setColorAt(0, SURFACE)
        fade.setColorAt(1, _a(SURFACE, 0))
        p.fillRect(art, fade)
        bot = QLinearGradient(r.bottomLeft(), QPointF(r.left(), r.bottom() - 90))
        bot.setColorAt(0, _a(QColor(0, 0, 0), 120))
        bot.setColorAt(1, _a(QColor(0, 0, 0), 0))
        p.fillRect(r, bot)
        # texto
        x, y = r.left() + 40, r.top() + 34
        f = _font(self, 26, True)
        f.setLetterSpacing(QFont.AbsoluteSpacing, -0.5)
        p.setFont(f)
        fm = p.fontMetrics()
        p.setPen(TEXT)
        p.drawText(QPointF(x, y + fm.ascent()), self.title)
        y2 = y + fm.height()
        p.setPen(ACCENT)
        p.drawText(QPointF(x, y2 + fm.ascent()), self.title2[0])
        p.setPen(TEXT)
        p.drawText(QPointF(x + fm.horizontalAdvance(self.title2[0]), y2 + fm.ascent()), self.title2[1])
        p.setFont(_font(self, 10.5))
        p.setPen(QColor("#B4B6C0"))
        p.drawText(QRectF(x, y2 + fm.height() + 10, 460, 48), Qt.AlignLeft | Qt.TextWordWrap, self.sub)
        if self.items:
            p.setFont(_font(self, 9, True))
            p.setPen(QColor(255, 255, 255, 200))
            p.drawText(QRectF(art.right() - 330, r.top() + 18, 310, 20), Qt.AlignRight | Qt.AlignVCenter,
                       self.items[self.idx][1])
            n = min(len(self.items), 8)
            dx = r.center().x() + 80 - n * 8
            for i in range(n):
                on = i == self.idx % n
                p.setPen(Qt.NoPen)
                p.setBrush(ACCENT if on else QColor(255, 255, 255, 90))
                p.drawRoundedRect(QRectF(dx, r.bottom() - 26, 18 if on else 7, 7), 3.5, 3.5)
                dx += 26 if on else 15
        p.setClipping(False)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(LINE, 1))
        p.drawPath(path)


# ======================= cartoes =======================
class WallCard(QWidget, _HoverMixin):
    activated = Signal(str)
    favorite = Signal(str)

    def __init__(self, key: str, title: str, thumb, badge: str = "", fav: bool = False,
                 sub: str = "", action: str = "Aplicar", parent=None):
        super().__init__(parent)
        self.key, self.title, self.thumb, self.badge, self.fav, self.sub = key, title, thumb, badge, fav, sub
        self.action = action
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumSize(200, 140)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setFixedHeight(150)
        self._init_hover()

    def _heart_rect(self) -> QRectF:
        return QRectF(self.width() - 42, 10, 32, 32)

    def mouseReleaseEvent(self, e) -> None:
        if e.button() != Qt.LeftButton:
            return
        if self._heart_rect().contains(e.position()):
            self.fav = not self.fav
            self.update()
            self.favorite.emit(self.key)
        else:
            self.activated.emit(self.key)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        lift = 2 * self.hv
        r = QRectF(self.rect()).adjusted(1, 3 - lift, -1, -1 - lift)
        if self.hv > 0:  # sombra curta, sem cor
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, int(90 * self.hv)))
            p.drawRoundedRect(r.adjusted(4, 8, -4, 6), 14, 14)
        path = QPainterPath()
        path.addRoundedRect(r, 14, 14)
        p.save()
        p.setClipPath(path)
        _cover(p, load_pix(self.thumb), r, 1.0 + 0.04 * self.hv)
        g = QLinearGradient(r.bottomLeft(), r.topLeft())
        g.setColorAt(0, QColor(0, 0, 0, 215))
        g.setColorAt(0.55, QColor(0, 0, 0, 0))
        p.fillRect(r, g)
        p.restore()
        if self.badge:
            p.setFont(_font(self, 8, True))
            bw = p.fontMetrics().horizontalAdvance(self.badge) + 14
            br = QRectF(r.left() + 10, r.top() + 10, bw, 20)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, 150))
            p.drawRoundedRect(br, 6, 6)
            p.setPen(TEXT)
            p.drawText(br, Qt.AlignCenter, self.badge)
        hr = self._heart_rect().translated(0, -lift)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, 120))
        p.drawRoundedRect(hr, 9, 9)
        if self.fav:
            p.save()
            draw_icon(p, "heart", hr.adjusted(7, 7, -7, -7), ACCENT, 2.2)
            p.restore()
        else:
            draw_icon(p, "heart", hr.adjusted(7, 7, -7, -7), TEXT, 1.8)
        p.setFont(_font(self, 10, True))
        p.setPen(TEXT)
        tr = QRectF(r.left() + 14, r.bottom() - (44 if self.sub else 34), r.width() - (120 if self.action else 28), 22)
        p.drawText(tr, Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(self.title, Qt.ElideRight, int(tr.width())))
        if self.sub:
            p.setFont(_font(self, 8.5))
            p.setPen(QColor("#C2C4CC"))
            p.drawText(QRectF(r.left() + 14, r.bottom() - 24, r.width() - 28, 16), Qt.AlignLeft | Qt.AlignVCenter, self.sub)
        if self.hv > 0.05 and self.action:
            p.setOpacity(self.hv)
            p.setFont(_font(self, 9, True))
            aw = p.fontMetrics().horizontalAdvance(self.action) + 26
            ar = QRectF(r.right() - aw - 12, r.bottom() - 40, aw, 28)
            p.setPen(Qt.NoPen)
            p.setBrush(ACCENT)
            p.drawRoundedRect(ar, 8, 8)
            p.setPen(QColor("#0B0B0E") if ACCENT.lightness() > 190 else QColor("white"))
            p.drawText(ar, Qt.AlignCenter, self.action)
            p.setOpacity(1)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(ACCENT if self.hv > 0.5 else QColor(255, 255, 255, 22 + int(40 * self.hv)), 1.4 if self.hv > 0.5 else 1))
        p.drawPath(path)


class CategoryCard(WallCard):
    def __init__(self, name: str, count: int, thumb, parent=None):
        super().__init__(f"cat:{name}", name, thumb, sub=f"{count} wallpaper{'s' if count != 1 else ''}",
                         action="", parent=parent)
        self.setFixedHeight(112)
        self.setMinimumWidth(140)

    def _heart_rect(self) -> QRectF:
        return QRectF(-100, -100, 1, 1)

    def paintEvent(self, e) -> None:
        super().paintEvent(e)


class SectionHeader(QWidget):
    more = Signal()

    def __init__(self, title: str, more_text: str = "Ver todas", parent=None):
        super().__init__(parent)
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 6, 0, 2)
        self.lbl = QLabel(title)
        self.lbl.setStyleSheet("font-size:17px; font-weight:700; background:transparent;")
        h.addSpacing(12)
        h.addWidget(self.lbl)
        h.addStretch(1)
        if more_text:
            b = QPushButton(f"{more_text}  →")
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet("QPushButton { background: transparent; border: none; color: #8B8D98; font-weight:600; }"
                            "QPushButton:hover { color: #EDEDF0; }")
            b.clicked.connect(self.more)
            h.addWidget(b)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(ACCENT)
        p.drawRoundedRect(QRectF(0, self.height() / 2 - 8, 3.5, 16), 1.75, 1.75)


class CardRow(QWidget):
    """Linha/grade de cartoes com N colunas; so recria os cartoes quando os dados mudam."""

    def __init__(self, columns: int, parent=None):
        super().__init__(parent)
        self.columns = columns
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(16)
        self.grid.setVerticalSpacing(16)
        self.sig = None
        self.empty = QLabel("", objectName="muted")

    def set_cards(self, sig, factory, empty_text: str = "") -> None:
        if sig == self.sig:
            return
        self.sig = sig
        while self.grid.count():
            w = self.grid.takeAt(0).widget()
            if w and w is not self.empty:
                w.deleteLater()
        cards = factory()
        if not cards:
            self.empty.setText(empty_text)
            self.grid.addWidget(self.empty, 0, 0)
            return
        for i, c in enumerate(cards):
            self.grid.addWidget(c, i // self.columns, i % self.columns)
        for c in range(self.columns):
            self.grid.setColumnStretch(c, 1)


class Swatches(QWidget):
    """Bolinhas para escolher a cor do app."""
    picked = Signal(str)

    def __init__(self, options: list, current: str, parent=None):
        super().__init__(parent)
        self.options = options  # [(key, label, color)]
        self.current = current
        self.setFixedHeight(40)
        self.setMinimumWidth(len(options) * 40)
        self.setCursor(Qt.PointingHandCursor)
        self.setMouseTracking(True)

    def mouseMoveEvent(self, e) -> None:
        i = int(e.position().x() // 40)
        if 0 <= i < len(self.options):
            self.setToolTip(self.options[i][1])

    def mouseReleaseEvent(self, e) -> None:
        i = int(e.position().x() // 40)
        if 0 <= i < len(self.options):
            self.current = self.options[i][0]
            self.update()
            self.picked.emit(self.current)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        for i, (key, _label, color) in enumerate(self.options):
            c = QRectF(i * 40 + 6, 6, 28, 28)
            if key == self.current:
                p.setPen(QPen(QColor("white"), 2))
                p.setBrush(Qt.NoBrush)
                p.drawEllipse(c.adjusted(-3, -3, 3, 3))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(color))
            p.drawEllipse(c)
