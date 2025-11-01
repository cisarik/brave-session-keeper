# -*- coding: utf-8 -*-
# Slovenské komentáre — konfiguračné hodnoty + env overrides

import os


def _int_env(name: str, default: int) -> int:
    """Načíta celé číslo z prostredia, inak vráti default."""
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    try:
        return int(raw, 10)
    except ValueError:
        return default


def _float_env(name: str, default: float) -> float:
    """Načíta float z prostredia, inak vráti default."""
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _expand(path: str) -> str:
    """Rozbalí ~ a env premenné v ceste."""
    return os.path.expanduser(os.path.expandvars(path))


CDP_HOST = os.environ.get("BSK_HOST", "127.0.0.1")
CDP_PORT = _int_env("BSK_PORT", 9222)

# Jazyk (default angličtina)
LANGUAGE = os.environ.get("BSK_LANG", "en").strip().lower() or "en"

CDP_RPC_TIMEOUT = _float_env("BSK_RPC_TIMEOUT", 3.0)

ATTACH_BACKOFF_MS = _int_env("BSK_ATTACH_MS", 20)
MAX_RETRIES = _int_env("BSK_MAX_RETRIES", 3)
RETRY_BACKOFF_MS_BASE = _int_env("BSK_BACKOFF_BASE", 50)

DEFAULT_SESSIONS_DIR = _expand(os.environ.get("BSK_SESSIONS_DIR", "~/BraveSessionKeeper/sessions"))
LOG_FILE = _expand(os.environ.get("BSK_LOG_FILE", "~/BraveSessionKeeper/logs/brave-keeper.log"))

OFFSCREEN_LEFT = -50000
OFFSCREEN_TOP = -50000
OFFSCREEN_W = 100
OFFSCREEN_H = 100
