
# -*- coding: utf-8 -*-
# Slovenské komentáre — tray UI

import os, threading, platform, subprocess
import pystray
from pystray import MenuItem as Item, Menu
from PIL import Image
from . import config
from .session_manager import save_session, restore_session
from .os_helpers import is_macos, macos_choose_open_json, macos_choose_save_json, macos_display_notification, open_file_in_os
from .logger import log, log_platform_info

ICON_PATH = os.path.join(os.path.dirname(__file__), "icon.png")
ICON = Image.open(ICON_PATH)

def brave_command(cdp_port: int):
    \"\"\"Vráti príkaz (list) na spustenie Brave s --remote-debugging-port.\"\"\"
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

def notify(title, msg):
    \"\"\"Jednoduchá notifikácia per OS.\"\"\"
    if is_macos():
        macos_display_notification(title, msg)
    else:
        print(f"[{title}] {msg}")

# ---------- Actions ----------

def action_show_version(icon, item):
    log_platform_info()
    notify("Brave Session Keeper", "Platform info logged.")

def action_launch_brave(icon, item):
    try:
        cmd = brave_command(config.CDP_PORT)
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        notify("Brave Session Keeper", f"Brave spustený s CDP na porte {config.CDP_PORT}.")
    except Exception as e:
        notify("Chyba", f"Spustenie Brave zlyhalo: {e}")
        log("error", "launch_brave failed", error=str(e))

def _quick_save_worker(path):
    try:
        result = save_session(path)
        summary = result.get("summary", {})
        windows_count = summary.get("windows_count", 0)
        tabs_count = summary.get("tabs_count", 0)
        elapsed_ms = summary.get("elapsed_ms")
        extra = f", {elapsed_ms} ms" if elapsed_ms is not None else ""
        notify("Session uložená", f"Okná: {windows_count}, karty: {tabs_count}{extra} -> {result.get('path', path)}")
    except Exception as e:
        notify("Chyba", f"Uloženie zlyhalo: {e}")
        log("error", "quick_save failed", error=str(e))

def _quick_restore_worker(path):
    try:
        result = restore_session(path, no_flash=True)
        if result.get("ok"):
            summary = result.get("summary", {})
            windows_count = summary.get("windows_count", 0)
            tabs_count = summary.get("tabs_count", 0)
            elapsed_ms = summary.get("elapsed_ms")
            extra = f", {elapsed_ms} ms" if elapsed_ms is not None else ""
            notify("Obnova", f"Okná: {windows_count}, karty: {tabs_count}{extra}")
        else:
            notify("Obnova", "Nepodarilo sa.")
    except Exception as e:
        notify("Chyba", f"Obnova zlyhala: {e}")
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
    \"\"\"Interaktívne uloženie (macOS: osascript dialóg; iné OS: fallback Quick Save).\"\"\"
    ensure_sessions_dir()
    if is_macos():
        default_path = os.path.join(config.DEFAULT_SESSIONS_DIR, "brave_session.json")
        path = macos_choose_save_json(default_path)
        if not path:
            return
        threading.Thread(target=_quick_save_worker, args=(path,), daemon=True).start()
    else:
        notify("Info", "Interactive Save zatiaľ iba na macOS – použijem Quick Save.")
        action_quick_save(icon, item)

def action_restore_session(icon, item):
    \"\"\"Interaktívna obnova (macOS: osascript dialóg; iné OS: Quick Restore).\"\"\"
    ensure_sessions_dir()
    if is_macos():
        path = macos_choose_open_json(config.DEFAULT_SESSIONS_DIR)
        if not path:
            return
        threading.Thread(target=_quick_restore_worker, args=(path,), daemon=True).start()
    else:
        notify("Info", "Interactive Restore zatiaľ iba na macOS – použijem Quick Restore.")
        action_quick_restore(icon, item)

def action_open_log(icon, item):
    open_file_in_os(config.LOG_FILE)

def run_tray():
    log("info", "tray.start")
    log_platform_info()
    menu = Menu(
        Item("Show Version Info", action_show_version),
        Item("Spustiť Brave s CDP", action_launch_brave),
        Item("Quick Save (default)", action_quick_save),
        Item("Quick Restore (last)", action_quick_restore),
        Item("Uložiť session…", action_save_session),
        Item("Obnoviť session…", action_restore_session),
        Item("Open Log File", action_open_log),
        Item("Ukončiť", lambda icon, item: icon.stop())
    )
    icon = pystray.Icon("BraveSessionKeeper", ICON, "Brave Session Keeper", menu)
    icon.run()

if __name__ == "__main__":
    run_tray()
