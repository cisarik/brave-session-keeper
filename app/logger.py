# -*- coding: utf-8 -*-
# Slovenské komentáre — JSON-line logovanie

import json, os, platform, threading, time, traceback, sys
from . import config

_LOG_PATH = config.LOG_FILE
_LOCK = threading.Lock()

def _ensure_dir(path: str):
    """Vytvorí nadradený adresár logu, ak chýba."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)

def log(level: str, msg: str, **context):
    """Zapíše JSON záznam do log súboru."""
    record = {
        "ts": time.time(),
        "level": level,
        "msg": msg,
        "thread": threading.current_thread().name,
    }
    if context:
        record.update(context)
    line = json.dumps(record, ensure_ascii=False)
    try:
        _ensure_dir(_LOG_PATH)
        with _LOCK:
            with open(_LOG_PATH, "a", encoding="utf-8") as f:
                f.write(line + "\n")
    except Exception:
        traceback.print_exc()

def log_exception(exc: BaseException, msg: str = "exception", **context):
    """Vypíše výnimku do logu s tracebackom."""
    context.setdefault("error", str(exc))
    context["trace"] = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
    log("error", msg, **context)

def log_platform_info():
    """Zapíše info o platforme (OS, Python, uv env...)."""
    info = {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "python": sys.version,
        "executable": sys.executable,
        "cwd": os.getcwd(),
    }
    log("info", "platform.info", **info)
