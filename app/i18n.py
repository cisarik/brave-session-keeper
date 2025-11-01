# -*- coding: utf-8 -*-
# Slovenské komentáre — jednoduchá I18N vrstva s fallbackom na angličtinu

from typing import Dict, Iterable
from . import config

DEFAULT_LANGUAGE = "en"

LANG_STRINGS: Dict[str, Dict[str, str]] = {
    "en": {
        "app.title": "Brave Session Keeper",
        "language.native": "English",
        "menu.open_settings": "Brave Session Keeper",
        "tab.language": "Language",
        "tab.general": "General",
        "tab.about": "About",
        "menu.show_version": "Show Version Info",
        "menu.launch_brave": "Launch Brave with CDP",
        "menu.quick_save": "Quick Save (default)",
        "menu.quick_restore": "Quick Restore (last)",
        "menu.save": "Save Session…",
        "menu.restore": "Restore Session…",
        "menu.open_log": "Open Log File",
        "menu.quit": "Quit",
        "notify.settings_open_failed.body": "Could not open settings window: {error}",
        "notify.info.title": "Brave Session Keeper",
        "notify.error.title": "Error",
        "notify.platform_info.body": "Platform info logged.",
        "notify.launch_success.body": "Brave launched with CDP on port {port}.",
        "notify.launch_failed.body": "Failed to launch Brave: {error}",
        "notify.session_saved.title": "Session Saved",
        "notify.session_saved.body": "Windows: {windows}, tabs: {tabs}{duration} -> {path}",
        "notify.save_failed.body": "Save failed: {error}",
        "notify.restore_done.title": "Restore Complete",
        "notify.restore_done.body": "Windows: {windows}, tabs: {tabs}{duration}",
        "notify.restore_failed_generic.body": "Could not restore session.",
        "notify.restore_failed.body": "Restore failed: {error}",
        "notify.interactive_save_unavailable.body": "Interactive Save is currently macOS-only – falling back to Quick Save.",
        "notify.interactive_restore_unavailable.body": "Interactive Restore is currently macOS-only – falling back to Quick Restore.",
        "notify.language_change.body": "Language set to {language}.",
        "window.settings.title": "Brave Session Keeper",
        "settings.theme.dark": "Dark",
        "settings.theme.light": "Light",
        "settings.language.heading": "Language Preferences",
        "settings.language.select": "Interface language",
        "settings.language.match_system": "Match system language",
        "settings.language.preview": "Menu preview",
        "settings.language.restart_hint": "Changes apply to new tray sessions.",
        "settings.language.save": "Save language",
        "settings.general.heading": "Core Settings",
        "settings.general.cdp_host": "CDP host",
        "settings.general.cdp_port": "CDP port",
        "settings.general.attach": "Attach micro-sleep (ms)",
        "settings.general.retries": "Max retries",
        "settings.general.timeout": "RPC timeout (s)",
        "settings.general.offscreen": "Off-screen staging",
        "settings.general.sessions_dir": "Sessions directory",
        "settings.general.log_file": "Log file",
        "settings.general.notifications": "Show completion notifications",
        "settings.general.no_flash": "No-flicker restore",
        "settings.general.save": "Save settings",
        "settings.about.heading": "About Brave Session Keeper",
        "settings.about.mission": "Mission",
        "settings.about.features": "Key Features",
        "settings.about.limitations": "Limitations",
        "settings.about.troubleshooting": "Troubleshooting",
        "settings.about.license": "License",
        "settings.about.close": "Close",
        "settings.general.saved": "Settings saved.",
        "settings.general.not_implemented": "Saving preferences is coming soon.",
    },
    "sk": {
        "app.title": "Brave Session Keeper",
        "language.native": "Slovenčina",
        "menu.open_settings": "Brave Session Keeper",
        "tab.language": "Jazyk",
        "tab.general": "Všeobecné",
        "tab.about": "O aplikácii",
        "menu.show_version": "Zobraziť info o verzii",
        "menu.launch_brave": "Spustiť Brave s CDP",
        "menu.quick_save": "Rýchle uloženie (default)",
        "menu.quick_restore": "Rýchla obnova (last)",
        "menu.save": "Uložiť session…",
        "menu.restore": "Obnoviť session…",
        "menu.open_log": "Otvoriť log súbor",
        "menu.quit": "Ukončiť",
        "notify.settings_open_failed.body": "Nedá sa otvoriť okno nastavení: {error}",
        "notify.info.title": "Brave Session Keeper",
        "notify.error.title": "Chyba",
        "notify.platform_info.body": "Info o platforme zapísané v logu.",
        "notify.launch_success.body": "Brave spustený s CDP na porte {port}.",
        "notify.launch_failed.body": "Spustenie Brave zlyhalo: {error}",
        "notify.session_saved.title": "Session uložená",
        "notify.session_saved.body": "Okná: {windows}, karty: {tabs}{duration} -> {path}",
        "notify.save_failed.body": "Uloženie zlyhalo: {error}",
        "notify.restore_done.title": "Obnova hotová",
        "notify.restore_done.body": "Okná: {windows}, karty: {tabs}{duration}",
        "notify.restore_failed_generic.body": "Session sa nepodarilo obnoviť.",
        "notify.restore_failed.body": "Obnova zlyhala: {error}",
        "notify.interactive_save_unavailable.body": "Interaktívne uloženie je aktuálne iba na macOS – použijem Rýchle uloženie.",
        "notify.interactive_restore_unavailable.body": "Interaktívna obnova je aktuálne iba na macOS – použijem Rýchlu obnovu.",
        "notify.language_change.body": "Jazyk nastavený na {language}.",
        "window.settings.title": "Brave Session Keeper",
        "settings.theme.dark": "Tmavá",
        "settings.theme.light": "Svetlá",
        "settings.language.heading": "Jazykové nastavenia",
        "settings.language.select": "Jazyk rozhrania",
        "settings.language.match_system": "Použiť jazyk systému",
        "settings.language.preview": "Náhľad menu",
        "settings.language.restart_hint": "Zmena sa prejaví pri ďalšom spustení tray aplikácie.",
        "settings.language.save": "Uložiť jazyk",
        "settings.general.heading": "Základné nastavenia",
        "settings.general.cdp_host": "CDP host",
        "settings.general.cdp_port": "CDP port",
        "settings.general.attach": "Micro-sleep pri attach (ms)",
        "settings.general.retries": "Max počet pokusov",
        "settings.general.timeout": "RPC timeout (s)",
        "settings.general.offscreen": "Off-screen staging",
        "settings.general.sessions_dir": "Adresár sessions",
        "settings.general.log_file": "Log súbor",
        "settings.general.notifications": "Zobrazovať notifikácie po akciách",
        "settings.general.no_flash": "Obnova bez prebliknutia",
        "settings.general.save": "Uložiť nastavenia",
        "settings.about.heading": "O projekte Brave Session Keeper",
        "settings.about.mission": "Misia",
        "settings.about.features": "Hlavné funkcie",
        "settings.about.limitations": "Obmedzenia",
        "settings.about.troubleshooting": "Riešenie problémov",
        "settings.about.license": "Licencia",
        "settings.about.close": "Zavrieť",
        "settings.general.saved": "Nastavenia uložené.",
        "settings.general.not_implemented": "Ukladanie ešte nie je dostupné.",
    },
}

LANG_NAMES = {
    "en": "English",
    "sk": "Slovenčina",
}

_CURRENT_LANGUAGE = config.LANGUAGE if config.LANGUAGE in LANG_STRINGS else DEFAULT_LANGUAGE


def available_languages() -> Iterable[str]:
    """Vráti kódy dostupných jazykov."""
    return LANG_STRINGS.keys()


def get_language_label(code: str) -> str:
    """Vráti popis jazyka (napr. English)."""
    label = LANG_NAMES.get(code, code)
    if code in LANG_STRINGS:
        native = LANG_STRINGS[code].get("language.native")
        if native and native.lower() != label.lower():
            return f"{label} — {native}"
    return label


def get_current_language() -> str:
    """Aktuálny jazyk pre preklady."""
    return _CURRENT_LANGUAGE


def set_language(code: str) -> bool:
    """Zmení jazyk; vráti True ak bol úspešne zmenený."""
    global _CURRENT_LANGUAGE
    if code in LANG_STRINGS:
        _CURRENT_LANGUAGE = code
        return True
    return False


def t(key: str, **kwargs) -> str:
    """Preloží kľúč s parametrami; fallback je angličtina."""
    template = LANG_STRINGS.get(_CURRENT_LANGUAGE, LANG_STRINGS[DEFAULT_LANGUAGE]).get(key)
    if template is None:
        template = LANG_STRINGS[DEFAULT_LANGUAGE].get(key, key)
    try:
        return template.format(**kwargs)
    except KeyError:
        return template
