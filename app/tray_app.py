
# -*- coding: utf-8 -*-
# Slovenské komentáre — tray UI

import os, threading, platform, subprocess, sys
import pystray
from pystray import MenuItem as Item, Menu
from PIL import Image
from . import config
from .session_manager import save_session, restore_session
from .os_helpers import is_macos, macos_choose_open_json, macos_choose_save_json, macos_display_notification, open_file_in_os
from .logger import log, log_platform_info
from .i18n import t

ICON_PATH = os.path.join(os.path.dirname(__file__), "icon.png")
ICON = Image.open(ICON_PATH)
APP_TITLE = t("app.title")

def brave_command(cdp_port: int):
    """Vráti príkaz (list) na spustenie Brave s --remote-debugging-port."""
    sysname = platform.system().lower()
    if sysname == "darwin":
        path = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
        return [path, f"--remote-debugging-port={cdp_port}"]
    elif sysname == "windows":
        path = r"C:\\Program Files\\BraveSoftware\\Brave-Browser\\Application\\brave.exe"
        return [path, f"--remote-debugging-port={cdp_port}"]
    else:
        return ["brave", f"--remote-debugging-port={cdp_port}"]

def ensure_sessions_dir():
    os.makedirs(config.DEFAULT_SESSIONS_DIR, exist_ok=True)
    return config.DEFAULT_SESSIONS_DIR

def notify(title_key: str, body_key: str, **context):
    """Jednoduchá notifikácia per OS (preklady podľa aktuálneho jazyka)."""
    title = t(title_key, **context)
    message = t(body_key, **context)
    if is_macos():
        macos_display_notification(title, message)
    else:
        print(f"[{title}] {message}")

# ---------- Actions ----------

def action_show_version(icon, item):
    log_platform_info()
    notify("notify.info.title", "notify.platform_info.body")

def action_launch_brave(icon, item):
    try:
        cmd = brave_command(config.CDP_PORT)
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        notify("notify.info.title", "notify.launch_success.body", port=config.CDP_PORT)
    except Exception as e:
        notify("notify.error.title", "notify.launch_failed.body", error=str(e))
        log("error", "launch_brave failed", error=str(e))

def action_open_settings(icon, item):
    try:
        subprocess.Popen([sys.executable, "-m", "app.settings_window"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        notify("notify.error.title", "notify.settings_open_failed.body", error=str(e))
        log("error", "open_settings failed", error=str(e))

def _quick_save_worker(path):
    try:
        result = save_session(path)
        summary = result.get("summary", {})
        windows_count = summary.get("windows_count", 0)
        tabs_count = summary.get("tabs_count", 0)
        elapsed_ms = summary.get("elapsed_ms")
        duration = f", {elapsed_ms} ms" if elapsed_ms is not None else ""
        notify(
            "notify.session_saved.title",
            "notify.session_saved.body",
            windows=windows_count,
            tabs=tabs_count,
            duration=duration,
            path=result.get("path", path),
        )
    except Exception as e:
        notify("notify.error.title", "notify.save_failed.body", error=str(e))
        log("error", "quick_save failed", error=str(e))

def _quick_restore_worker(path):
    try:
        result = restore_session(path, no_flash=True)
        if result.get("ok"):
            summary = result.get("summary", {})
            windows_count = summary.get("windows_count", 0)
            tabs_count = summary.get("tabs_count", 0)
            elapsed_ms = summary.get("elapsed_ms")
            duration = f", {elapsed_ms} ms" if elapsed_ms is not None else ""
            notify(
                "notify.restore_done.title",
                "notify.restore_done.body",
                windows=windows_count,
                tabs=tabs_count,
                duration=duration,
            )
        else:
            notify("notify.error.title", "notify.restore_failed_generic.body")
    except Exception as e:
        notify("notify.error.title", "notify.restore_failed.body", error=str(e))
        log("error", "quick_restore failed", error=str(e))

def action_quick_save(icon, item):
    ensure_sessions_dir()
    path = os.path.join(config.DEFAULT_SESSIONS_DIR, "last.json")
    threading.Thread(target=_quick_save_worker, args=(path,), daemon=True).start()

def action_quick_restore(icon, item):
    ensure_sessions_dir()
    path = os.path.join(config.DEFAULT_SESSIONS_DIR, "last.json")
    threading.Thread(target=_quick_restore_worker, args=(path,), daemon=True).start()

def action_save_session(icon, item):
    """Interaktívne uloženie (macOS: osascript dialóg; iné OS: fallback Quick Save)."""
    ensure_sessions_dir()
    if is_macos():
        default_path = os.path.join(config.DEFAULT_SESSIONS_DIR, "brave_session.json")
        path = macos_choose_save_json(default_path)
        if not path:
            return
        threading.Thread(target=_quick_save_worker, args=(path,), daemon=True).start()
    else:
        notify("notify.info.title", "notify.interactive_save_unavailable.body")
        action_quick_save(icon, item)

def action_restore_session(icon, item):
    """Interaktívna obnova (macOS: osascript dialóg; iné OS: Quick Restore)."""
    ensure_sessions_dir()
    if is_macos():
        path = macos_choose_open_json(config.DEFAULT_SESSIONS_DIR)
        if not path:
            return
        threading.Thread(target=_quick_restore_worker, args=(path,), daemon=True).start()
    else:
        notify("notify.info.title", "notify.interactive_restore_unavailable.body")
        action_quick_restore(icon, item)

def action_open_log(icon, item):
    open_file_in_os(config.LOG_FILE)

def run_tray():
    log("info", "tray.start")
    log_platform_info()
    menu = Menu(
        Item(t("menu.open_settings"), action_open_settings),
        Item(t("menu.show_version"), action_show_version),
        Item(t("menu.launch_brave"), action_launch_brave),
        Item(t("menu.quick_save"), action_quick_save),
        Item(t("menu.quick_restore"), action_quick_restore),
        Item(t("menu.save"), action_save_session),
        Item(t("menu.restore"), action_restore_session),
        Item(t("menu.open_log"), action_open_log),
        Item(t("menu.quit"), lambda icon, item: icon.stop())
    )
    icon = pystray.Icon("BraveSessionKeeper", ICON, APP_TITLE, menu)
    icon.run()

if __name__ == "__main__":
    run_tray()
