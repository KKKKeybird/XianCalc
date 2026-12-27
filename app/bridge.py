"""Native boundary. No window or WebView objects enter the child process."""

import json
import multiprocessing as mp
import os
import re
import sys
import tempfile
import time
from pathlib import Path
from threading import Lock

from .messages import present


def _worker(pipe):
    from .worksheet import Worksheet, failure

    worksheet, query = Worksheet(), Worksheet()
    while True:
        try:
            req = pipe.recv()
        except EOFError:
            break
        try:
            sheet = query if req.get("query") else worksheet
            if sheet is query and (
                len(req["items"]) != 1 or req["items"][0].get("mode") != "query"
            ):
                raise ValueError("invalid query")
            pipe.send(sheet.handle(req))
        except Exception as exc:
            pipe.send(present({"error": failure(exc)}))


class Runner:
    def __init__(self):
        self._ctx = mp.get_context("spawn")
        self._pipe = self._child = None
        self._lock = Lock()
        self._cutoff = 0
        self._closed = False

    def _start(self):
        self._pipe, send = self._ctx.Pipe()
        self._child = self._ctx.Process(target=_worker, args=(send,), daemon=True)
        self._child.start()
        send.close()

    def _stop(self):
        if self._child:
            self._pipe.close()
            self._child.join(0.04)
            if self._child.is_alive():
                self._child.kill()
                self._child.join(1)
            self._child = None

    def cancel(self, generation):
        self._cutoff = max(self._cutoff, generation)

    def close(self, *_):
        self._closed = True
        with self._lock:
            self._stop()

    def request(self, req, timeout=9):
        seq = req["seq"]
        with self._lock:
            if self._closed or seq <= self._cutoff:
                return {"cancelled": True}
            try:
                if self._child is None:
                    self._start()
                self._pipe.send(req)
                end = time.monotonic() + timeout
                while not self._pipe.poll(0.03):
                    if self._closed or seq <= self._cutoff:
                        self._stop()
                        return {"cancelled": True}
                    if time.monotonic() > end:
                        self._stop()
                        return present({"error": "timeout"})
                return self._pipe.recv()
            except (EOFError, BrokenPipeError, OSError):
                self._stop()
                return present({"error": "workerExit"})


def data_dir():
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/XianCalc"
    if os.name == "nt":
        return Path(os.getenv("APPDATA", Path.home())) / "XianCalc"
    return Path(os.getenv("XDG_DATA_HOME", Path.home() / ".local/share")) / "xiancalc"


def validate(doc):
    if not isinstance(doc, dict) or doc.get("version") != 1:
        raise ValueError("未知工作区版本")
    rows = doc.get("items")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 80:
        raise ValueError("工作区需要 1 到 80 行")
    if (
        doc.get("domain") not in ("real", "complex")
        or type(doc.get("digits")) is not int
        or not 3 <= doc["digits"] <= 100
    ):
        raise ValueError("无效的数学环境")
    if not isinstance(doc.get("name"), str) or len(doc["name"]) > 64:
        raise ValueError("无效的工作区名称")
    for row in rows:
        if not isinstance(row, dict) or row.get("mode") not in ("auto", "equation", "define"):
            raise ValueError("无效的表达式类型")
        for key, size in [("latex", 1024), ("snapshot", 7000)]:
            val = row.get(key, "")
            if (
                not isinstance(val, str)
                or len(val) > size
                or re.search(
                    r"\\(?:html|href|url|style|class|include|css|require|unicode|def|newcommand)",
                    val,
                    re.I,
                )
            ):
                raise ValueError("公式超出长度或包含不支持的命令")
    if len(json.dumps(doc, ensure_ascii=False).encode()) > 512000:
        raise ValueError("工作区过大")
    return doc


def query_state(data):
    """Keep only preferences and bounded input history. Do not persist results."""
    if not isinstance(data, dict) or data.get("view") not in ("classic", "workbench"):
        raise ValueError("无效的视图")
    history = data.get("history")
    if not isinstance(history, list) or len(history) > 24:
        raise ValueError("历史记录超出上限")

    def settings(row):
        if (
            not isinstance(row, dict)
            or row.get("domain") not in ("real", "complex")
            or type(row.get("digits")) is not int
            or not 3 <= row["digits"] <= 100
        ):
            raise ValueError("无效的查询设置")
        return {"domain": row["domain"], "digits": row["digits"]}

    clean = []
    for row in history:
        opts = settings(row)
        latex = row.get("latex")
        if (
            not isinstance(latex, str)
            or not 0 < len(latex) <= 1024
            or re.search(
                r"\\(?:html|href|url|style|class|include|css|require|unicode|def|newcommand)",
                latex,
                re.I,
            )
        ):
            raise ValueError("无效的历史记录")
        clean.append({**opts, "latex": latex})
    language = data.get("language")
    return {
        "view": data["view"],
        "history": clean,
        "language": language if language in ("zh-CN", "en") else "zh-CN",
        **settings(data),
    }


def read(path):
    if path.stat().st_size > 512000:
        raise ValueError("文件过大")
    return validate(json.loads(path.read_text(encoding="utf-8")))


def write(path, doc):
    content = json.dumps(validate(doc), ensure_ascii=False, separators=(",", ":"))
    atomic_write(path, content)


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as f:
        try:
            f.write(content)
            f.close()
            os.replace(f.name, path)
        finally:
            Path(f.name).unlink(missing_ok=True)


def workspace_types(language):
    return ("XianCalc workspace (*.xian)" if language == "en" else "弦算工作区 (*.xian)",)


class Api:
    def __init__(self, storage=None):
        self._runner = Runner()
        self._storage = (storage or data_dir()) / "session.json"
        self._save_lock = Lock()
        self._revision = 0
        self._query_revision = 0
        self._query_file = self._storage.with_name("queries.json")
        self._window = None

    def preview(self, source):
        from .input import preview

        return preview(source)

    def calculate(self, req):
        return self._runner.request(req, timeout=5 if req["action"] != "calc" else 10)

    def cancel(self, seq):
        self._runner.cancel(seq)

    def restore(self):
        if not self._storage.exists():
            return {}
        try:
            return {"doc": read(self._storage)}
        except (ValueError, UnicodeError):
            # Keep malformed data recoverable instead of overwriting the only copy.
            self._storage.replace(self._storage.with_name(f"session-invalid-{time.time_ns()}.json"))
            return present({"error": "sessionInvalid"})
        except OSError:
            self._storage = self._storage.with_name(f"session-recovered-{time.time_ns()}.json")
            return present({"error": "sessionRecovery"})

    def autosave(self, doc, revision):
        with self._save_lock:
            if revision > self._revision:
                write(self._storage, doc)
                self._revision = revision

    def preferences(self):
        try:
            if self._query_file.exists() and self._query_file.stat().st_size < 200000:
                return query_state(json.loads(self._query_file.read_text(encoding="utf-8")))
        except (ValueError, OSError, UnicodeError):
            return present({"error": "preferencesInvalid"})
        return {}

    def save_preferences(self, data, revision):
        with self._save_lock:
            if revision > self._query_revision:
                atomic_write(self._query_file, json.dumps(query_state(data), ensure_ascii=False))
                self._query_revision = revision

    def save(self, doc, language="zh-CN"):
        import webview

        name = re.sub(r'[\\/:*?"<>|]', "_", doc["name"] or "XianCalc") + ".xian"
        paths = self._window.create_file_dialog(
            webview.FileDialog.SAVE, save_filename=name, file_types=workspace_types(language)
        )
        if not paths:
            return False
        path = Path(paths if isinstance(paths, str) else paths[0])
        write(path, doc)
        return True

    def load(self, language="zh-CN"):
        import webview

        paths = self._window.create_file_dialog(
            webview.FileDialog.OPEN, file_types=workspace_types(language)
        )
        if paths:
            return read(Path(paths[0]))

    def copy(self, text):
        import pyperclip

        pyperclip.copy(str(text)[:16000])
