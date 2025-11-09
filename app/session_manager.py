
# -*- coding: utf-8 -*-
# Slovenské komentáre — save/restore bez prebliknutia + retry/backoff + logovanie

import json, os, time
from time import sleep
from .cdp_ws import WSClient, CDP, get_ws_url
from .logger import log
from . import config

def _connect(host: str | None = None, port: int | None = None):
    """Pripojí sa k zvolenému CDP endpointu (host:port)."""
    if host is None:
        host = config.CDP_HOST
    if port is None:
        port = config.CDP_PORT
    host, port, path, secure = get_ws_url(host, port)
    ws = WSClient(host, port, path, use_ssl=secure, timeout=config.CDP_RPC_TIMEOUT)
    return CDP(ws), ws

def _is_http(u: str) -> bool:
    return isinstance(u, str) and (u.startswith("http://") or u.startswith("https://"))

def _retry(fn, *args, **kwargs):
    for attempt in range(1, config.MAX_RETRIES + 1):
        t0 = time.time()
        try:
            res = fn(*args, **kwargs)
            dt = int((time.time() - t0)*1000)
            log("debug", "rpc ok", fn=getattr(fn, "__name__", str(fn)), ms=dt, attempt=attempt)
            return res
        except Exception as e:
            dt = int((time.time() - t0)*1000)
            log("warn", "rpc failed", fn=getattr(fn, "__name__", str(fn)), ms=dt, attempt=attempt, error=str(e))
            if attempt >= config.MAX_RETRIES:
                raise
            back = config.RETRY_BACKOFF_MS_BASE * (2 ** (attempt - 1)) / 1000.0
            sleep(back)
    raise RuntimeError("unreachable")

def save_session(out_path: str):
    """Uloží aktuálnu session do JSON: zoznam okien s bounds + zoznam URL kariet."""
    t_start = time.time()
    endpoints = config.get_endpoints()
    log("info", "save_session.start", out=out_path, endpoints=len(endpoints))
    all_windows = []
    total_pages = 0
    for (host, port) in endpoints:
        cdp, ws = _connect(host, port)
        try:
            targets = _retry(cdp.target_get_targets).get("targetInfos", [])
            pages = [t for t in targets if t.get("type") == "page"]
            total_pages += len(pages)
            log("info", "save_session.targets", pages=len(pages), targets=len(targets), endpoint=f"{host}:{port}")
            windows = {}  # windowId -> {"bounds": {...}, "tabs": [{"url","title","isActiveVisible"}]}
            for t in pages:
                tid = t["targetId"]; url = t.get("url","" ); title = t.get("title","" )
                if not _is_http(url):
                    continue
                try:
                    w = _retry(cdp.browser_get_window_for_target, tid)
                    win_id = w["windowId"]
                    if win_id not in windows:
                        b = _retry(cdp.browser_get_window_bounds, win_id).get("bounds", {})
                        windows[win_id] = {"bounds": b, "tabs": []}
                    # Heuristika aktívneho tabu: visible v fokusovanom okne
                    is_visible = False
                    try:
                        att = _retry(cdp.target_attach, tid, True)
                        sid = att["sessionId"]
                        try:
                            val = _retry(cdp.runtime_evaluate, sid, "document.visibilityState").get("result", {}).get("value")
                            is_visible = (val == "visible")
                        finally:
                            _retry(cdp.target_detach, sid)
                        sleep(config.ATTACH_BACKOFF_MS/1000.0)
                    except Exception as e:
                        log("warn", "visibilityState failed", targetId=tid, error=str(e))
                    windows[win_id]["tabs"].append({"url": url, "title": title, "isActiveVisible": bool(is_visible)})
                except Exception as e:
                    log("warn", "window mapping failed", targetId=tid, error=str(e))
                    windows.setdefault(0, {"bounds": {}, "tabs": []})["tabs"].append({"url": url, "title": title, "isActiveVisible": False})

            for win_id in sorted(windows.keys()):
                tabs = windows[win_id]["tabs"]
                vis = [i+1 for i,t in enumerate(tabs) if t.get("isActiveVisible")]
                active_idx = vis[0] if len(vis)==1 else 0
                all_windows.append({
                    "browser": {"host": host, "port": port},
                    "bounds": windows[win_id]["bounds"],  # PIXELS
                    "tabs":   [{"url": t["url"], "title": t["title"]} for t in tabs],
                    "activeTabIndex": active_idx
                })
        finally:
            ws.close()

    out = {"createdAt": int(time.time()), "windows": all_windows}
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    windows_count = len(out["windows"])
    tabs_count = sum(len(w["tabs"]) for w in out["windows"])
    elapsed_ms = int((time.time() - t_start) * 1000)
    summary = {"windows_count": windows_count, "tabs_count": tabs_count, "elapsed_ms": elapsed_ms, "endpoints": len(endpoints)}
    log("info", "save_session.done", windows=windows_count, tabs=tabs_count, endpoints=len(endpoints), pages=total_pages)
    log("info", "save_session.summary", summary=summary)
    return {"path": out_path, "summary": summary}

def _set_bounds_offscreen(cdp: CDP, window_id: int):
    """Presunie okno mimo obrazovky, aby sa minimalizovalo prebliknutie."""
    bounds = {
        "left": config.OFFSCREEN_LEFT,
        "top":  config.OFFSCREEN_TOP,
        "width": config.OFFSCREEN_W,
        "height": config.OFFSCREEN_H,
        "windowState": "normal",
    }
    try:
        _retry(cdp.browser_set_window_bounds, window_id, bounds)
    except Exception as e:
        log("warn", "offscreen failed", windowId=window_id, error=str(e))

def restore_session(in_path: str, no_flash: bool = True):
    """Obnoví session z JSON. Pokúsi sa vyhnúť prebliknutiu (no_flash=True)."""
    with open(in_path, "r", encoding="utf-8") as f:
        session = json.load(f)
    t_start = time.time()
    windows_list = session.get("windows", [])
    log("info", "restore_session.start", src=in_path, windows=len(windows_list))

    # Zoskup okná podľa endpointu (host,port). Ak chýba, použije sa default.
    groups: dict[tuple[str,int], list] = {}
    for w in windows_list:
        binfo = w.get("browser") or {}
        host = binfo.get("host", config.CDP_HOST)
        port = int(binfo.get("port", config.CDP_PORT))
        groups.setdefault((host, port), []).append(w)

    restored_windows = 0
    restored_tabs = 0
    for (host, port), wins in groups.items():
        cdp, ws = _connect(host, port)
        try:
            for w in wins:
                tabs = [t for t in w.get("tabs", []) if _is_http(t.get("url",""))]
                if not tabs:
                    continue
                restored_windows += 1
                restored_tabs += len(tabs)
                first_url = tabs[0]["url"]

                # 1) Nové okno s prvým tabom na pozadí (ak nepodporuje background, fallback bez neho).
                try:
                    t1 = _retry(cdp.target_create_target, url=first_url, newWindow=True, background=True)
                except Exception as e:
                    log("warn", "createTarget background unsupported, falling back", error=str(e), endpoint=f"{host}:{port}")
                    t1 = _retry(cdp.target_create_target, url=first_url, newWindow=True)
                t1id = t1.get("targetId")

                # 2) Zisti windowId; dočasne off-screen (no_flash)
                win_id = None
                try:
                    win = _retry(cdp.browser_get_window_for_target, t1id)
                    win_id = win["windowId"]
                    if no_flash:
                        _set_bounds_offscreen(cdp, win_id)
                except Exception as e:
                    log("warn", "get_window_for_target failed", error=str(e), endpoint=f"{host}:{port}")

                # 3) Fokus na off-screen okno, aby nové karty išli do neho
                try:
                    att = _retry(cdp.target_attach, t1id, True); sid = att["sessionId"]
                    try:
                        _retry(cdp.page_bring_to_front, sid)   # správne volanie
                    finally:
                        _retry(cdp.target_detach, sid)
                    sleep(config.ATTACH_BACKOFF_MS/1000.0)
                except Exception as e:
                    log("warn", "bring_to_front failed", error=str(e), endpoint=f"{host}:{port}")

                # 4) Zvyšné karty
                for t in tabs[1:]:
                    u = t["url"]
                    try:
                        _retry(cdp.target_create_target, url=u, background=True)
                    except Exception as e:
                        log("warn", "createTarget (bg) failed, retry fg", url=u, error=str(e), endpoint=f"{host}:{port}")
                        _retry(cdp.target_create_target, url=u)

                # 5) Finálne bounds
                if win_id is not None:
                    b = w.get("bounds", {}) or {}
                    bounds = {}
                    state = b.get("windowState")
                    if state and state in ("minimized","maximized","fullscreen"):
                        bounds["windowState"] = state
                    if (not state) or state == "normal":
                        for k in ("left","top","width","height"):
                            if k in b: bounds[k] = b[k]
                        bounds["windowState"] = "normal"
                    if bounds:
                        try:
                            _retry(cdp.browser_set_window_bounds, win_id, bounds)
                        except Exception as e:
                            log("warn", "setWindowBounds failed", error=str(e), endpoint=f"{host}:{port}")
        finally:
            ws.close()

    elapsed_ms = int((time.time() - t_start) * 1000)
    summary = {"windows_count": restored_windows, "tabs_count": restored_tabs, "elapsed_ms": elapsed_ms, "endpoints": len(groups)}
    log("info", "restore_session.done", windows=restored_windows, tabs=restored_tabs, endpoints=len(groups))
    log("info", "restore_session.summary", summary=summary)
    return {"ok": True, "summary": summary}
