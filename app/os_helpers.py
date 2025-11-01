
# -*- coding: utf-8 -*-
# Slovenské komentáre — per-OS helpery

import os, platform, subprocess, shlex
from .logger import log

def is_macos():
    return platform.system().lower() == "darwin"

def open_file_in_os(path: str):
    """Otvorí súbor v predvolenej aplikácii podľa OS."""
    try:
        if is_macos():
            subprocess.run(["open", path], check=False)
        elif platform.system().lower() == "windows":
            subprocess.run(["cmd", "/c", "start", "", path], shell=True, check=False)
        else:
            subprocess.run(["xdg-open", path], check=False)
    except Exception as e:
        log("warn", "open_file_in_os failed", error=str(e), path=path)

# ---- macOS AppleScript dialógy ----

def macos_display_notification(title: str, message: str):
    """Notifikácia cez osascript (nepotrebuje GUI toolkit)."""
    try:
        script = f'display notification {shlex.quote(message)} with title {shlex.quote(title)}'
        subprocess.run(["osascript", "-e", script], check=False)
    except Exception as e:
        log("warn", "macos_display_notification failed", error=str(e))

def macos_choose_save_json(default_path: str):
    """Vráti cestu vybranú v 'choose file name', alebo None pri zrušení."""
    try:
        default_dir = os.path.dirname(default_path)
        default_name = os.path.basename(default_path)
        osa = f'''
        set defLoc to POSIX file {shlex.quote(default_dir)}
        set defName to {shlex.quote(default_name)}
        set f to choose file name with prompt "Save session JSON" default name defName default location defLoc
        POSIX path of f
        '''
        r = subprocess.run(["osascript", "-e", osa], capture_output=True, text=True)
        if r.returncode != 0:
            return None
        path = r.stdout.strip()
        if not path.lower().endswith(".json"):
            path += ".json"
        return path
    except Exception as e:
        log("error", "macos_choose_save_json failed", error=str(e))
        return None

def macos_choose_open_json(default_dir: str):
    """Vráti cestu k JSON súboru z 'choose file', alebo None pri zrušení."""
    try:
        osa = f'''
        set defLoc to POSIX file {shlex.quote(default_dir)}
        set f to choose file with prompt "Open session JSON" of type {{"json"}} default location defLoc
        POSIX path of f
        '''
        r = subprocess.run(["osascript", "-e", osa], capture_output=True, text=True)
        if r.returncode != 0:
            return None
        return r.stdout.strip()
    except Exception as e:
        log("error", "macos_choose_open_json failed", error=str(e))
        return None
