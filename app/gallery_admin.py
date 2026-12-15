"""SouzaPaper - publicacao na galeria compartilhada (modo administrador).

A galeria e um repositorio publico do GitHub com:
  catalog.json      lista que o painel de todo mundo le
  wallpapers/<id>   arquivos (ate 95 MB cada)
  thumbs/<id>.jpg   miniaturas
Quem tem um token do dono do repositorio ve o botao "+ Adicionar": o app envia o
arquivo e a miniatura pela API de conteudo do GitHub e atualiza o catalogo. O
token fica criptografado com o DPAPI do Windows (so este usuario, neste PC).
"""
import base64
import ctypes
import hashlib
import json
import logging
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest

log = logging.getLogger("SouzaPaper")

MAX_BYTES = 95 * 1024 * 1024  # o GitHub recusa arquivos de 100 MB ou mais
VIDEO = {".mp4", ".webm", ".mkv", ".mov", ".m4v", ".avi", ".wmv"}
GIF = {".gif"}


# ---------- DPAPI ----------
class _BLOB(ctypes.Structure):
    _fields_ = [("cbData", ctypes.c_uint32), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _dpapi(data: bytes, protect: bool) -> bytes:
    if sys.platform != "win32":
        raise OSError("DPAPI so existe no Windows.")
    crypt32, kernel32 = ctypes.windll.crypt32, ctypes.windll.kernel32
    buf = ctypes.create_string_buffer(data, len(data))
    src = _BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    out = _BLOB()
    fn = crypt32.CryptProtectData if protect else crypt32.CryptUnprotectData
    if not fn(ctypes.byref(src), None, None, None, None, 0x1, ctypes.byref(out)):  # UI_FORBIDDEN
        raise OSError(f"DPAPI falhou ({ctypes.GetLastError()}).")
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        kernel32.LocalFree(out.pbData)


class AdminStore:
    def __init__(self, path: Path):
        self.path = path
        self._cache = None

    def token(self) -> str:
        if self._cache is not None:
            return self._cache
        try:
            raw = base64.b64decode(json.loads(self.path.read_text(encoding="utf-8"))["t"])
            self._cache = _dpapi(raw, protect=False).decode("utf-8")
        except (OSError, ValueError, KeyError) as exc:
            if self.path.exists():
                log.warning("Token de admin ilegivel: %s", exc)
            self._cache = ""
        return self._cache

    def save(self, token: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        enc = base64.b64encode(_dpapi(token.strip().encode("utf-8"), protect=True)).decode()
        self.path.write_text(json.dumps({"t": enc}), encoding="utf-8")
        self._cache = token.strip()

    def remove(self) -> None:
        self.path.unlink(missing_ok=True)
        self._cache = ""


def slug(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")[:60] or "wallpaper"


def kind_for(ext: str) -> str:
    return "video" if ext in VIDEO else ("gif" if ext in GIF else "image")


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------- publicacao ----------
class GalleryPublisher(QObject):
    """Envia wallpapers para o repositorio da galeria. Uma fila por vez."""
    progress = Signal(int, int)        # enviados, total (do arquivo atual)
    status = Signal(str)
    finished = Signal(bool, str)       # ok, mensagem

    def __init__(self, owner: str, repo: str, branch: str, store: AdminStore, user_agent: bytes, parent=None):
        super().__init__(parent)
        self.owner, self.repo, self.branch, self.store, self.ua = owner, repo, branch, store, user_agent
        self.net = QNetworkAccessManager(self)
        self.busy = False
        self.jobs = []
        self.catalog = None
        self.catalog_sha = None
        self.added = []

    def _api(self, path: str) -> str:
        return f"https://api.github.com/repos/{self.owner}/{self.repo}/contents/{path}"

    def _req(self, url: str, token: str = "") -> QNetworkRequest:
        req = QNetworkRequest(QUrl(url))
        req.setRawHeader(b"User-Agent", self.ua)
        req.setRawHeader(b"Accept", b"application/vnd.github+json")
        req.setRawHeader(b"X-GitHub-Api-Version", b"2022-11-28")
        req.setRawHeader(b"Authorization", f"Bearer {token or self.store.token()}".encode())
        req.setHeader(QNetworkRequest.ContentTypeHeader, "application/json")
        req.setTransferTimeout(0)
        return req

    @staticmethod
    def _http(reply):
        code = reply.attribute(QNetworkRequest.HttpStatusCodeAttribute)
        data = bytes(reply.readAll())
        reply.deleteLater()
        try:
            body = json.loads(data) if data else {}
        except ValueError:
            body = {}
        return code, body

    def _fail(self, msg: str) -> None:
        log.error("Galeria: %s", msg)
        self.busy = False
        self.jobs.clear()
        self.finished.emit(False, msg)

    @staticmethod
    def _explain(code) -> str:
        return {401: "Token recusado pelo GitHub (inválido ou expirado).",
                403: "O token não tem permissão de escrita no repositório da galeria.",
                404: "Repositório da galeria não encontrado para este token.",
                409: "A galeria mudou durante o envio. Tente de novo.",
                413: "Arquivo grande demais para o GitHub.",
                422: "O GitHub recusou o arquivo (nome repetido ou grande demais)."}.get(
            code, f"Falha na comunicação com o GitHub (HTTP {code}).")

    # 1) le o catalogo atual (com o sha, exigido para atualizar)
    def publish(self, files: list, thumbs: dict, categories: dict | None = None) -> None:
        """files: caminhos locais; thumbs: caminho -> miniatura jpg/png ja gerada (pode faltar)."""
        if self.busy:
            self.finished.emit(False, "Já existe um envio em andamento.")
            return
        if not self.store.token():
            self.finished.emit(False, "Modo administrador não configurado.")
            return
        self.busy = True
        self.pending_files, self.pending_thumbs, self.added = list(files), dict(thumbs), []
        self.pending_cats = dict(categories or {})
        self.status.emit("Lendo a galeria atual...")
        reply = self.net.get(self._req(self._api("catalog.json") + f"?ref={self.branch}"))
        reply.finished.connect(lambda: self._on_catalog(reply))

    def _on_catalog(self, reply) -> None:
        code, body = self._http(reply)
        if code == 404:
            self.catalog, self.catalog_sha = {"version": 1, "updated": "", "wallpapers": []}, None
        elif code == 200:
            try:
                self.catalog = json.loads(base64.b64decode(body["content"]))
                self.catalog_sha = body["sha"]
            except (KeyError, ValueError) as exc:
                self._fail(f"catalog.json ilegível: {exc}")
                return
        else:
            self._fail(self._explain(code))
            return
        self._plan()

    # 2) monta a fila de arquivos (pula duplicados e grandes demais)
    def _plan(self) -> None:
        known = {w.get("sha256") for w in self.catalog["wallpapers"]}
        ids = {w["id"] for w in self.catalog["wallpapers"]}
        self.jobs, skipped = [], []
        for f in self.pending_files:
            p = Path(f)
            try:
                size = p.stat().st_size
                digest = hashlib.sha256(p.read_bytes()).hexdigest() if size <= MAX_BYTES else ""
            except OSError as exc:
                skipped.append(f"{p.name}: {exc}")
                continue
            if size > MAX_BYTES:
                skipped.append(f"{p.name}: maior que 95 MB")
                continue
            if digest in known:
                skipped.append(f"{p.name}: já está na galeria")
                continue
            base = slug(p.stem)
            wid, n = base, 2
            while wid in ids:
                wid, n = f"{base}-{n}", n + 1
            ids.add(wid)
            known.add(digest)
            ext = p.suffix.lower()
            entry = {"id": wid, "title": p.stem.replace("_", " ").replace("-", " ").strip(),
                     "kind": kind_for(ext), "file": f"wallpapers/{wid}{ext}",
                     "thumb": f"thumbs/{wid}.jpg", "size": size, "sha256": digest, "added": now_iso()}
            if self.pending_cats.get(f):
                entry["category"] = self.pending_cats[f]
            self.jobs.append((str(p), entry["file"], entry))
            thumb = self.pending_thumbs.get(f)
            if thumb and Path(thumb).is_file():
                entry["thumb"] = f"thumbs/{wid}{Path(thumb).suffix.lower()}"
                self.jobs.append((thumb, entry["thumb"], None))
            elif entry["kind"] != "video":
                entry["thumb"] = entry["file"]  # imagem serve de miniatura
        self.skipped = skipped
        if not self.jobs:
            self._fail("Nada para enviar. " + "; ".join(skipped))
            return
        self._next()

    # 3) envia um arquivo por vez
    def _next(self) -> None:
        if not self.jobs:
            self._write_catalog()
            return
        local, remote, entry = self.jobs.pop(0)
        try:
            data = Path(local).read_bytes()
        except OSError as exc:
            self._fail(f"Não foi possível ler {Path(local).name}: {exc}")
            return
        self.status.emit(f"Enviando {Path(local).name}...")
        payload = json.dumps({"message": f"Galeria: {Path(remote).name}", "branch": self.branch,
                              "content": base64.b64encode(data).decode()}).encode()
        del data
        reply = self.net.put(self._req(self._api(remote)), payload)
        reply.uploadProgress.connect(lambda s, t: self.progress.emit(s, t))
        reply.finished.connect(lambda: self._on_put(reply, entry))

    def _on_put(self, reply, entry) -> None:
        code, _ = self._http(reply)
        if code not in (200, 201):
            # o que ja subiu entra no catalogo, para nao ficar perdido
            if self.added:
                self.jobs.clear()
                self._write_catalog(partial=self._explain(code))
            else:
                self._fail(self._explain(code))
            return
        if entry is not None:
            self.added.append(entry)
        self._next()

    # 4) grava o catalogo com os novos no topo
    def _write_catalog(self, partial: str = "") -> None:
        self.catalog["wallpapers"] = self.added + self.catalog["wallpapers"]
        self.catalog["updated"] = now_iso()
        self._put_catalog(f"Galeria: +{len(self.added)} wallpaper(s)",
                          lambda ok, msg: self._done(ok, msg, partial))

    def _put_catalog(self, message: str, cb) -> None:
        text = json.dumps(self.catalog, indent=2, ensure_ascii=False) + "\n"
        body = {"message": message, "branch": self.branch,
                "content": base64.b64encode(text.encode("utf-8")).decode()}
        if self.catalog_sha:
            body["sha"] = self.catalog_sha
        self.status.emit("Atualizando o catálogo...")
        reply = self.net.put(self._req(self._api("catalog.json")), json.dumps(body).encode())

        def done():
            code, resp = self._http(reply)
            if code in (200, 201):
                self.catalog_sha = resp.get("content", {}).get("sha", self.catalog_sha)
                cb(True, "")
            else:
                cb(False, self._explain(code))

        reply.finished.connect(done)

    def _done(self, ok: bool, msg: str, partial: str) -> None:
        self.busy = False
        if not ok:
            self.finished.emit(False, f"Os arquivos subiram, mas o catálogo não foi atualizado: {msg}")
            return
        text = f"{len(self.added)} wallpaper(s) publicados para todos."
        if partial:
            text += f" Parou antes do fim: {partial}"
        if self.skipped:
            text += " Ignorados: " + "; ".join(self.skipped)
        self.finished.emit(not partial, text)

    # ---------- remover ----------
    def unpublish(self, wid: str) -> None:
        """Tira o wallpaper do catalogo (some do painel de todos)."""
        if self.busy:
            self.finished.emit(False, "Já existe um envio em andamento.")
            return
        self.busy = True
        reply = self.net.get(self._req(self._api("catalog.json") + f"?ref={self.branch}"))

        def got():
            code, body = self._http(reply)
            if code != 200:
                self._fail(self._explain(code))
                return
            try:
                self.catalog = json.loads(base64.b64decode(body["content"]))
                self.catalog_sha = body["sha"]
            except (KeyError, ValueError) as exc:
                self._fail(f"catalog.json ilegível: {exc}")
                return
            before = len(self.catalog["wallpapers"])
            self.catalog["wallpapers"] = [w for w in self.catalog["wallpapers"] if w["id"] != wid]
            if len(self.catalog["wallpapers"]) == before:
                self._fail("Esse wallpaper já não está na galeria.")
                return
            self.catalog["updated"] = now_iso()

            def written(ok, msg):
                self.busy = False
                self.finished.emit(ok, "Removido da galeria de todos." if ok else msg)

            self._put_catalog(f"Galeria: remove {wid}", written)

        reply.finished.connect(got)

    # ---------- token ----------
    def check_token(self, token: str, callback) -> None:
        """Confere se o token consegue escrever no repositorio da galeria."""
        reply = self.net.get(self._req(f"https://api.github.com/repos/{self.owner}/{self.repo}", token.strip()))

        def done():
            code, body = self._http(reply)
            if code != 200:
                callback(False, "Token inválido ou sem acesso ao repositório da galeria.")
                return
            perms = body.get("permissions", {}) if isinstance(body, dict) else {}
            if perms.get("push") or perms.get("admin") or perms.get("maintain"):
                callback(True, "Modo administrador ativado.")
            else:
                callback(False, "O token só tem leitura. Dê permissão Contents: Read and write.")

        reply.finished.connect(done)
