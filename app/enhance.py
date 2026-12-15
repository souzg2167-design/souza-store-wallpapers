"""Aba "Melhorar qualidade": upscale local com Real-ESRGAN (ncnn-vulkan), com o DeepAI como alternativa."""
from __future__ import annotations

import logging
import re
import shutil
import ssl
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from PySide6.QtCore import QPointF, QProcess, QRectF, Qt, QThread, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QImage, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (QComboBox, QFileDialog, QHBoxLayout, QLabel, QMessageBox, QProgressBar,
                               QVBoxLayout, QWidget)

import ui_v3 as v3

log = logging.getLogger("souzapaper.enhance")

ESRGAN_URL = ("https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/"
              "realesrgan-ncnn-vulkan-20220424-windows.zip")
DEEPAI_URL = "https://deepai.org/machine-learning-model/torch-srgan"
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
MODELS = [("Foto / realista", "realesrgan-x4plus"), ("Anime / desenho", "realesrgan-x4plus-anime")]
TARGETS = [("Tela 4K (3840 px)", 3840), ("Tela 2K (2560 px)", 2560), ("4x do original", 0), ("2x do original", -2)]


class Downloader(QThread):
    """Baixa e extrai o Real-ESRGAN uma vez em APP_DIR/tools/realesrgan."""
    progress = Signal(int)
    done = Signal(str)  # caminho do exe, ou "" se falhou
    failed = Signal(str)

    def __init__(self, dest: Path) -> None:
        super().__init__()
        self.dest = dest

    def run(self) -> None:
        tmp = Path(tempfile.gettempdir()) / "souzapaper_esrgan.zip"
        try:
            ctx = ssl.create_default_context()
            req = urllib.request.Request(ESRGAN_URL, headers={"User-Agent": "SouzaPaper"})
            with urllib.request.urlopen(req, timeout=60, context=ctx) as r, open(tmp, "wb") as f:
                total = int(r.headers.get("Content-Length") or 0)
                got = 0
                while chunk := r.read(1 << 16):
                    f.write(chunk)
                    got += len(chunk)
                    if total:
                        self.progress.emit(int(got * 100 / total))
            if self.dest.exists():
                shutil.rmtree(self.dest, ignore_errors=True)
            self.dest.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(tmp) as z:
                for m in z.infolist():
                    target = (self.dest / m.filename).resolve()
                    if not str(target).startswith(str(self.dest.resolve())):
                        raise ValueError("zip inválido")
                z.extractall(self.dest)
            exe = next(self.dest.rglob("realesrgan-ncnn-vulkan.exe"), None)
            if not exe:
                raise FileNotFoundError("realesrgan-ncnn-vulkan.exe não veio no pacote")
            self.done.emit(str(exe))
        except Exception as e:  # rede, disco, zip
            log.exception("download do Real-ESRGAN falhou")
            self.failed.emit(str(e))
        finally:
            tmp.unlink(missing_ok=True)


class CompareView(QWidget):
    """Antes/depois com divisória arrastável."""

    def __init__(self) -> None:
        super().__init__()
        self.before = QPixmap()
        self.after = QPixmap()
        self.split = 0.5
        self.setMinimumHeight(320)
        self.setCursor(Qt.SplitHCursor)

    def set_images(self, before: QPixmap, after: QPixmap | None = None) -> None:
        self.before = before
        self.after = after or QPixmap()
        self.update()

    def _move(self, x: float) -> None:
        self.split = min(1.0, max(0.0, x / max(1, self.width())))
        self.update()

    def mousePressEvent(self, e) -> None:
        self._move(e.position().x())

    def mouseMoveEvent(self, e) -> None:
        if e.buttons() & Qt.LeftButton:
            self._move(e.position().x())

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        clip = QPainterPath()
        clip.addRoundedRect(r, 14, 14)
        p.fillPath(clip, QColor(v3.SURFACE))
        p.setClipPath(clip)
        if self.before.isNull():
            p.setPen(QColor(v3.MUTED))
            p.drawText(r, Qt.AlignCenter, "Escolha um wallpaper (imagem) para melhorar")
            p.end()
            return
        sz = self.before.size().scaled(r.size().toSize(), Qt.KeepAspectRatio)
        box = QRectF(r.center().x() - sz.width() / 2, r.center().y() - sz.height() / 2, sz.width(), sz.height())
        p.drawPixmap(box, self.before, QRectF(self.before.rect()))
        if not self.after.isNull():
            sx = box.left() + box.width() * self.split
            p.save()
            p.setClipRect(QRectF(sx, box.top(), box.right() - sx, box.height()), Qt.IntersectClip)
            p.drawPixmap(box, self.after, QRectF(self.after.rect()))
            p.restore()
            p.setPen(QPen(QColor("#FFFFFF"), 2))
            p.drawLine(QPointF(sx, box.top()), QPointF(sx, box.bottom()))
            p.setBrush(QColor(v3.ACCENT))
            p.drawEllipse(QPointF(sx, box.center().y()), 9, 9)
            p.setPen(QColor("#FFFFFF"))
            p.drawText(QRectF(box.left() + 12, box.top() + 10, 120, 22), Qt.AlignLeft, "ANTES")
            p.drawText(QRectF(box.right() - 132, box.top() + 10, 120, 22), Qt.AlignRight, "DEPOIS")
        p.end()


class EnhancePage(QWidget):
    def __init__(self, main, app_dir: Path, out_dir: Path) -> None:
        super().__init__(objectName="page")
        self.main = main
        self.tool_dir = Path(app_dir) / "tools" / "realesrgan"
        self.out_dir = Path(out_dir)
        self.source: Path | None = None
        self.result: Path | None = None
        self.raw_out: Path | None = None
        self.proc: QProcess | None = None
        self.dl: Downloader | None = None

        v = QVBoxLayout(self)
        v.setContentsMargins(28, 24, 28, 24)
        v.setSpacing(14)
        v.addWidget(QLabel("Melhorar qualidade", objectName="h1"))
        v.addWidget(QLabel("Aumenta a resolução e tira o borrado de wallpapers fracos com IA (Real-ESRGAN), "
                           "direto no seu PC, de graça. Funciona com imagens.", objectName="muted", wordWrap=True))

        row = QHBoxLayout()
        row.setSpacing(10)
        self.pick_lib = QComboBox()
        self.pick_lib.setMinimumWidth(260)
        self.pick_lib.activated.connect(lambda _i: self._choose(self.pick_lib.currentData()))
        row.addWidget(self.pick_lib, 1)
        b = v3.AccentButton("Abrir arquivo", ghost=True)
        b.clicked.connect(self._open_file)
        row.addWidget(b)
        self.model = QComboBox()
        for label, key in MODELS:
            self.model.addItem(label, key)
        row.addWidget(self.model)
        self.target = QComboBox()
        for label, key in TARGETS:
            self.target.addItem(label, key)
        row.addWidget(self.target)
        self.run_btn = v3.AccentButton("Melhorar", "sparkle")
        self.run_btn.clicked.connect(self.start)
        row.addWidget(self.run_btn)
        v.addLayout(row)

        self.view = CompareView()
        v.addWidget(self.view, 1)
        self.bar = QProgressBar(maximum=100, textVisible=False)
        self.bar.setFixedHeight(6)
        self.bar.hide()
        v.addWidget(self.bar)
        self.status = QLabel("", objectName="muted", wordWrap=True)
        v.addWidget(self.status)

        foot = QHBoxLayout()
        foot.setSpacing(10)
        self.save_btn = v3.AccentButton("Usar como wallpaper", "download")
        self.save_btn.clicked.connect(self.use_result)
        self.pub_btn = v3.AccentButton("Publicar versão melhorada", ghost=True)
        self.pub_btn.clicked.connect(self.publish_result)
        deep = v3.AccentButton("Abrir DeepAI (site)", ghost=True)
        deep.setToolTip("Alternativa online: envie a imagem no site e baixe o resultado")
        deep.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(DEEPAI_URL)))
        foot.addWidget(self.save_btn)
        foot.addWidget(self.pub_btn)
        foot.addStretch(1)
        foot.addWidget(deep)
        v.addLayout(foot)
        self._sync_buttons()

    # ---------- escolha ----------
    def showEvent(self, e) -> None:
        super().showEvent(e)
        self.refresh_library()

    def refresh_library(self) -> None:
        cur = self.pick_lib.currentData()
        self.pick_lib.blockSignals(True)
        self.pick_lib.clear()
        self.pick_lib.addItem("Escolher da biblioteca...", None)
        for pth in self.main.config.data["library"]:
            if Path(pth).suffix.lower() in IMAGE_EXT and Path(pth).exists():
                self.pick_lib.addItem(Path(pth).name, pth)
        i = self.pick_lib.findData(cur)
        self.pick_lib.setCurrentIndex(max(i, 0))
        self.pick_lib.blockSignals(False)

    def _open_file(self) -> None:
        exts = " ".join(f"*{e}" for e in sorted(IMAGE_EXT))
        f, _ = QFileDialog.getOpenFileName(self, "Escolher imagem", "", f"Imagens ({exts})")
        if f:
            self._choose(f)

    def _choose(self, path) -> None:
        if not path:
            return
        pix = QPixmap(str(path))
        if pix.isNull():
            QMessageBox.warning(self, "SouzaPaper", "Não consegui abrir essa imagem.")
            return
        self.source = Path(path)
        self.result = None
        self.view.set_images(pix)
        self.status.setText(f"{self.source.name} — {pix.width()}×{pix.height()} px")
        self._sync_buttons()

    def _sync_buttons(self) -> None:
        busy = self.proc is not None or self.dl is not None
        self.run_btn.setEnabled(bool(self.source) and not busy)
        self.save_btn.setVisible(bool(self.result))
        self.pub_btn.setVisible(bool(self.result) and self.main.gallery.is_admin)

    # ---------- execucao ----------
    def _exe(self) -> Path | None:
        return next(self.tool_dir.rglob("realesrgan-ncnn-vulkan.exe"), None) if self.tool_dir.exists() else None

    def start(self) -> None:
        if not self.source:
            return
        exe = self._exe()
        if not exe:
            self._download()
            return
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.raw_out = Path(tempfile.gettempdir()) / f"souzapaper_up_{self.source.stem}.png"
        self.raw_out.unlink(missing_ok=True)
        self.proc = QProcess(self)
        self.proc.setWorkingDirectory(str(exe.parent))
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self._read_progress)
        self.proc.finished.connect(self._finished)
        self.proc.errorOccurred.connect(lambda _err: self._fail("Não foi possível iniciar o Real-ESRGAN."))
        self.bar.setValue(0)
        self.bar.show()
        self.status.setText("Melhorando... (usa a placa de vídeo, pode levar alguns segundos)")
        self.proc.start(str(exe), ["-i", str(self.source), "-o", str(self.raw_out),
                                   "-n", self.model.currentData(), "-s", "4", "-f", "png"])
        self._sync_buttons()

    def _read_progress(self) -> None:
        txt = bytes(self.proc.readAllStandardOutput()).decode(errors="ignore")
        found = re.findall(r"(\d+(?:[.,]\d+)?)%", txt)
        if found:
            self.bar.setValue(int(float(found[-1].replace(",", "."))))

    def _fail(self, msg: str) -> None:
        if self.proc:
            self.proc.deleteLater()
        self.proc = None
        self.bar.hide()
        self.status.setText(msg + " Se o seu PC não tiver suporte, use o botão do DeepAI.")
        self.main.sounds.play("error")
        self._sync_buttons()

    def _finished(self, code: int, _status) -> None:
        if not (self.raw_out and self.raw_out.exists()) or code != 0:
            self._fail(f"A melhoria falhou (código {code}).")
            return
        self.proc.deleteLater()
        self.proc = None
        img = QImage(str(self.raw_out))
        src = QImage(str(self.source))
        mode = self.target.currentData()
        if mode > 0 and img.width() > mode:
            img = img.scaledToWidth(mode, Qt.SmoothTransformation)
        elif mode == -2:
            img = img.scaled(src.width() * 2, src.height() * 2, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        out = self.out_dir / f"{self.source.stem}_hd.png"
        n = 2
        while out.exists():
            out = self.out_dir / f"{self.source.stem}_hd{n}.png"
            n += 1
        if not img.save(str(out)):
            self._fail("Não consegui salvar o resultado.")
            return
        self.raw_out.unlink(missing_ok=True)
        self.result = out
        self.bar.hide()
        self.view.set_images(QPixmap.fromImage(src), QPixmap.fromImage(img))
        self.status.setText(f"Pronto: {src.width()}×{src.height()} → {img.width()}×{img.height()} px. "
                            "Arraste a linha para comparar. Salvo em " + str(out))
        self.main.sounds.play("success")
        self._sync_buttons()

    def _download(self) -> None:
        ok = QMessageBox.question(self, "SouzaPaper",
                                  "Para melhorar no próprio app é preciso baixar o motor de IA uma única vez "
                                  "(~45 MB). Baixar agora?")
        if ok != QMessageBox.Yes:
            return
        self.dl = Downloader(self.tool_dir)
        self.dl.progress.connect(self.bar.setValue)
        self.dl.done.connect(self._downloaded)
        self.dl.failed.connect(self._download_failed)
        self.bar.setValue(0)
        self.bar.show()
        self.status.setText("Baixando o motor de IA...")
        self.dl.start()
        self._sync_buttons()

    def _downloaded(self, _exe: str) -> None:
        self.dl.deleteLater()
        self.dl = None
        self.bar.hide()
        self.start()

    def _download_failed(self, err: str) -> None:
        self.dl.deleteLater()
        self.dl = None
        self._fail(f"Falha ao baixar o motor ({err}).")

    # ---------- resultado ----------
    def use_result(self) -> None:
        if not self.result:
            return
        self.main.add_paths([str(self.result)])
        self.main.apply_featured(str(self.result.resolve()))

    def publish_result(self) -> None:
        if self.result and self.main.gallery.is_admin:
            self.main.go(1)
            self.main.gallery.publish_files([str(self.result)])

    def shutdown(self) -> None:
        if self.proc and self.proc.state() != QProcess.NotRunning:
            self.proc.kill()
