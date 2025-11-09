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


def get_endpoints():
    """Vráti zoznam (host, port) CDP endpointov.

    Preferuje env premenné:
      - BSK_ENDPOINTS: CSV vo formáte "host:port,host:port" alebo zmiešané s portami
      - BSK_PORTS: CSV portov, použije sa CDP_HOST
    Inak vráti default (CDP_HOST, CDP_PORT).
    """
    raw_eps = os.environ.get("BSK_ENDPOINTS", "").strip()
    if raw_eps:
        out = []
        for item in (p.strip() for p in raw_eps.split(",") if p.strip()):
            if ":" in item:
                host, port_s = item.split(":", 1)
                try:
                    out.append((host.strip() or CDP_HOST, int(port_s)))
                except ValueError:
                    continue
            else:
                try:
                    out.append((CDP_HOST, int(item)))
                except ValueError:
                    continue
        if out:
            return out
    raw_ports = os.environ.get("BSK_PORTS", "").strip()
    if raw_ports:
        out = []
        for p in (x.strip() for x in raw_ports.split(",") if x.strip()):
            try:
                out.append((CDP_HOST, int(p)))
            except ValueError:
                continue
        if out:
            return out
    return [(CDP_HOST, CDP_PORT)]
