# -*- coding: utf-8 -*-
# Slovenské komentáre — nastavenia s Matrix Dark Forest témou

import json
import os
import platform
import sys
import tkinter as tk
from tkinter import messagebox

from . import config
from .i18n import (
    available_languages,
    get_current_language,
    get_language_label,
    set_language,
    t,
)
from .logger import log
from .theme import theme_token


SETTINGS_PATH = os.path.expanduser("~/BraveSessionKeeper/settings.json")


class SettingsWindow:
    """Matrix Dark Forest UI s tabmi Language / General / About."""

    def __init__(self):
        self.mode = "dark"

        self._cards = []
        self._entry_wrappers = []
        self._entries = []
        self._theme_buttons = []
        self._language_buttons = []
        self._toggles = []
        self.match_toggle = None
        self.notifications_toggle = None
        self.no_flash_toggle = None
        self.language_save_button = None
        self.general_save_button = None
        self.about_close_button = None

        self.root = tk.Tk()
        self.language_var = tk.StringVar(master=self.root, value=get_current_language())
        self.match_var = tk.BooleanVar(master=self.root, value=False)
        self.notifications_var = tk.BooleanVar(master=self.root, value=True)
        self.no_flash_var = tk.BooleanVar(master=self.root, value=True)
        self.root.title(t("window.settings.title"))
        self.root.geometry("880x600")
        self.root.minsize(760, 560)
        self.root.configure(bg=self._color("background"))

        self._build_ui()
        self._load_settings()
        self._refresh_theme()

    # --- Theme helpers ---

    def _palette(self):
        return theme_token(self.mode)["colors"]

    def _color(self, key: str) -> str:
        return self._palette()[key]

    def _font_heading(self, size=18, weight="bold"):
        return ("IBM Plex Sans", size, weight)

    def _font_body(self, size=13, weight="normal"):
        return ("IBM Plex Sans", size, weight)

    def _font_code(self, size=12):
        return ("JetBrains Mono", size)

    def _style_segment(self, button: tk.Widget, selected: bool, *, primary: bool = False):
        if selected:
            button.configure(
                bg=self._color("accent"),
                fg=self._color("background"),
                activebackground=self._color("accent_glow"),
                activeforeground=self._color("background"),
            )
        else:
            button.configure(
                bg=self._color("surface_alt"),
                fg=self._color("text_primary" if primary else "text_secondary"),
                activebackground=self._color("accent_glow"),
                activeforeground=self._color("background"),
            )

    def _make_segment_button(self, parent, text, command, selected=False, width=14, primary=False):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=self._font_body(12, "bold"),
            relief="flat",
            bd=0,
            padx=16,
            pady=8,
            highlightthickness=0,
        )
        self._style_segment(btn, selected, primary=primary)
        btn.pack(side="left", padx=6)
        return btn

    def _make_toggle(self, parent, text, variable: tk.BooleanVar):
        btn = tk.Checkbutton(
            parent,
            text=text,
            variable=variable,
            indicatoron=False,
            font=self._font_body(12, "bold"),
            relief="flat",
            bd=0,
            padx=16,
            pady=8,
            highlightthickness=0,
            command=self._refresh_theme,
        )
        btn._variable = variable
        self._toggles.append(btn)
        return btn

    def _make_entry(self, parent, value) -> tk.Entry:
        wrapper = tk.Frame(parent, bg=self._color("accent_glow"))
        entry = tk.Entry(
            wrapper,
            bg=self._color("surface_alt"),
            fg=self._color("text_primary"),
            insertbackground=self._color("accent"),
            relief="flat",
            font=self._font_code(12),
        )
        entry.insert(0, str(value))
        entry.pack(fill="x", padx=6, pady=4)
        self._entry_wrappers.append(wrapper)
        self._entries.append(entry)
        return wrapper, entry

    def _new_card(self, parent, *, padding=28):
        shadow = tk.Frame(parent, bg=self._color("accent_glow"))
        card = tk.Frame(
            shadow,
            bg=self._color("surface"),
            highlightthickness=2,
            highlightbackground=self._color("accent"),
            highlightcolor=self._color("accent"),
            bd=0,
            padx=padding,
            pady=padding,
        )
        card.pack(fill="both", expand=True, padx=6, pady=6)
        self._cards.append((shadow, card))
        return shadow, card

    def _label(self, parent, text, *, font=None, fg=None, bg=None, anchor="w", pady=0):
        lbl = tk.Label(
            parent,
            text=text,
            font=font or self._font_body(),
            fg=fg or self._color("text_primary"),
            bg=bg or parent.cget("bg"),
            anchor=anchor,
            justify="left",
            wraplength=640,
        )
        if isinstance(pady, tuple):
            lbl.pack(fill="x", pady=pady, anchor=anchor)
        else:
            lbl.pack(fill="x", pady=(pady, 0), anchor=anchor)
        return lbl

    # --- UI build ---

    def _build_ui(self):
        self.header = tk.Frame(self.root, bg=self._color("background"))
        self.header.pack(fill="x", padx=24, pady=(24, 12))

        self.title_label = tk.Label(
            self.header,
            text=t("window.settings.title"),
            font=self._font_heading(22, "bold"),
            fg=self._color("accent"),
            bg=self._color("background"),
        )
        self.title_label.pack(side="left")

        toggle_holder = tk.Frame(self.header, bg=self._color("background"))
        toggle_holder.pack(side="right")
        self._theme_buttons = []
        self._theme_buttons.append(
            ("dark", self._make_segment_button(
                toggle_holder,
                t("settings.theme.dark"),
                command=lambda: self._set_theme("dark"),
                selected=True,
                primary=True,
            ))
        )
        self._theme_buttons.append(
            ("light", self._make_segment_button(
                toggle_holder,
                t("settings.theme.light"),
                command=lambda: self._set_theme("light"),
                selected=False,
                primary=True,
            ))
        )

        self.tab_bar = tk.Frame(self.root, bg=self._color("background"))
        self.tab_bar.pack(fill="x", padx=24, pady=(4, 12))

        self.tab_content_holder = tk.Frame(self.root, bg=self._color("background"))
        self.tab_content_holder.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        self.tab_buttons = {}
        self.tab_content = {}

        tabs = [
            ("language", "tab.language", self._build_language_tab),
            ("general", "tab.general", self._build_general_tab),
            ("about", "tab.about", self._build_about_tab),
        ]

        for idx, (key, label_key, builder) in enumerate(tabs):
            btn = self._make_segment_button(
                self.tab_bar,
                t(label_key),
                command=lambda k=key: self._switch_tab(k),
                selected=(idx == 0),
                primary=True,
            )
            self.tab_buttons[key] = (label_key, btn)

            frame = tk.Frame(self.tab_content_holder, bg=self._color("background"))
            frame.place(relwidth=1, relheight=1)
            self.tab_content[key] = frame
            builder(frame)
            if idx != 0:
                frame.lower()

        self._active_tab = "language"
        self._switch_tab("language")

    def _build_language_tab(self, parent):
        shadow, card = self._new_card(parent)
        shadow.pack(fill="both", expand=True, pady=(12, 0))

        tk.Label(card, text=t("settings.language.heading"), font=self._font_heading(18, "bold"), fg=self._color("accent"), bg=card.cget("bg")).pack(anchor="w")

        tk.Label(card, text=t("settings.language.select"), font=self._font_body(12), fg=self._color("text_secondary"), bg=card.cget("bg")).pack(anchor="w", pady=(18, 8))

        language_row = tk.Frame(card, bg=card.cget("bg"))
        language_row.pack(anchor="w", pady=(0, 12))
        self._language_buttons = []
        for code in available_languages():
            btn = self._make_segment_button(
                language_row,
                text=get_language_label(code),
                command=lambda c=code: self._select_language(c),
                selected=(code == self.language_var.get()),
            )
            self._language_buttons.append((code, btn))

        match_btn = tk.Checkbutton(
            card,
            text=t("settings.language.match_system"),
            variable=self.match_var,
            indicatoron=False,
            font=self._font_body(12, "bold"),
            relief="flat",
            bd=0,
            padx=16,
            pady=8,
            highlightthickness=0,
            command=self._refresh_theme,
        )
        match_btn.pack(anchor="w", pady=4)
        match_btn._variable = self.match_var
        self._toggles.append(match_btn)
        self.match_toggle = match_btn

        tk.Label(card, text=t("settings.language.preview"), font=self._font_body(12), fg=self._color("text_secondary"), bg=card.cget("bg")).pack(anchor="w", pady=(20, 8))

        preview_shadow, preview_card = self._new_card(card, padding=16)
        preview_shadow.pack(fill="x")

        self.preview_labels = {
            "menu.quick_save": tk.Label(
                preview_card,
                text=t("menu.quick_save"),
                font=self._font_body(13, "bold"),
                fg=self._color("accent"),
                bg=preview_card.cget("bg"),
                anchor="w",
            ),
            "notify.session_saved.body": tk.Label(
                preview_card,
                text=t(
                    "notify.session_saved.body",
                    windows=3,
                    tabs=8,
                    duration=", 120 ms",
                    path="~/sessions/demo.json",
                ),
                font=self._font_body(11),
                fg=self._color("text_secondary"),
                bg=preview_card.cget("bg"),
                justify="left",
                wraplength=520,
            ),
        }
        self.preview_labels["menu.quick_save"].pack(fill="x", pady=(4, 6))
        self.preview_labels["notify.session_saved.body"].pack(fill="x", pady=(0, 4))

        tk.Label(
            card,
            text=t("settings.language.restart_hint"),
            font=self._font_body(11),
            fg=self._color("text_muted"),
            bg=card.cget("bg"),
        ).pack(fill="x", pady=(18, 12))

        self.language_save_button = tk.Button(
            card,
            text=t("settings.language.save"),
            command=self._on_save_language,
            font=self._font_body(12, "bold"),
            bg=self._color("accent"),
            fg=self._color("background"),
            activebackground=self._color("accent_glow"),
            activeforeground=self._color("background"),
            relief="flat",
            padx=18,
            pady=10,
            bd=0,
            highlightthickness=0,
        )
        self.language_save_button.pack(anchor="e", pady=(8, 0))

    def _build_general_tab(self, parent):
        shadow, card = self._new_card(parent)
        shadow.pack(fill="both", expand=True, pady=(12, 0))

        tk.Label(card, text=t("settings.general.heading"), font=self._font_heading(18, "bold"), fg=self._color("accent"), bg=card.cget("bg")).pack(anchor="w")

        grid = tk.Frame(card, bg=card.cget("bg"))
        grid.pack(fill="x", pady=(24, 0))

        def add_row(row, label_text, default):
            label = tk.Label(grid, text=label_text, font=self._font_body(12, "bold"), fg=self._color("text_secondary"), bg=grid.cget("bg"))
            label.grid(row=row, column=0, sticky="w", padx=(0, 16), pady=6)
            wrapper, entry = self._make_entry(grid, default)
            wrapper.grid(row=row, column=1, sticky="ew", pady=6)
            grid.columnconfigure(1, weight=1)
            return entry

        self.entry_host = add_row(0, t("settings.general.cdp_host"), config.CDP_HOST)
        self.entry_port = add_row(1, t("settings.general.cdp_port"), config.CDP_PORT)
        self.entry_attach = add_row(2, t("settings.general.attach"), config.ATTACH_BACKOFF_MS)
        self.entry_retries = add_row(3, t("settings.general.retries"), config.MAX_RETRIES)
        self.entry_timeout = add_row(4, t("settings.general.timeout"), config.CDP_RPC_TIMEOUT)

        tk.Label(
            grid,
            text=f"{t('settings.general.offscreen')}: ({config.OFFSCREEN_LEFT}, {config.OFFSCREEN_TOP}, {config.OFFSCREEN_W}×{config.OFFSCREEN_H})",
            font=self._font_body(11),
            fg=self._color("text_muted"),
            bg=grid.cget("bg"),
        ).grid(row=5, column=0, columnspan=2, sticky="w", pady=(14, 4))

        tk.Label(grid, text=t("settings.general.sessions_dir"), font=self._font_body(11, "bold"), fg=self._color("text_secondary"), bg=grid.cget("bg")).grid(row=6, column=0, sticky="w", pady=(14, 0))
        tk.Label(grid, text=config.DEFAULT_SESSIONS_DIR, font=self._font_code(), fg=self._color("text_primary"), bg=grid.cget("bg"), wraplength=400, justify="left").grid(row=6, column=1, sticky="w", pady=(14, 0))

        tk.Label(grid, text=t("settings.general.log_file"), font=self._font_body(11, "bold"), fg=self._color("text_secondary"), bg=grid.cget("bg")).grid(row=7, column=0, sticky="w", pady=(10, 0))
        tk.Label(grid, text=config.LOG_FILE, font=self._font_code(), fg=self._color("text_primary"), bg=grid.cget("bg"), wraplength=400, justify="left").grid(row=7, column=1, sticky="w", pady=(10, 0))

        self.notifications_toggle = self._make_toggle(grid, t("settings.general.notifications"), self.notifications_var)
        self.notifications_toggle.grid(column=0, row=8, columnspan=2, sticky="w", pady=(18, 4))

        self.no_flash_toggle = self._make_toggle(grid, t("settings.general.no_flash"), self.no_flash_var)
        self.no_flash_toggle.grid(column=0, row=9, columnspan=2, sticky="w", pady=(4, 18))

        self.general_save_button = tk.Button(
            card,
            text=t("settings.general.save"),
            command=self._on_save_general,
            font=self._font_body(12, "bold"),
            bg=self._color("accent"),
            fg=self._color("background"),
            activebackground=self._color("accent_glow"),
            activeforeground=self._color("background"),
            relief="flat",
            padx=18,
            pady=10,
            bd=0,
            highlightthickness=0,
        )
        self.general_save_button.pack(anchor="e", pady=(12, 0))

    def _build_about_tab(self, parent):
        shadow, card = self._new_card(parent)
        shadow.pack(fill="both", expand=True, pady=(12, 0))

        tk.Label(card, text=t("settings.about.heading"), font=self._font_heading(18, "bold"), fg=self._color("accent"), bg=card.cget("bg")).pack(anchor="w")

        text = tk.Text(
            card,
            wrap="word",
            height=16,
            relief="flat",
            bd=0,
            padx=8,
            pady=8,
            bg=self._color("surface_alt"),
            fg=self._color("text_primary"),
            insertbackground=self._color("accent"),
            highlightthickness=0,
            font=self._font_body(12),
        )
        text.insert("1.0", self._about_content())
        text.configure(state="disabled")
        text.pack(fill="both", expand=True, pady=(20, 12))
        self._about_text = text

        self.about_close_button = tk.Button(
            card,
            text=t("settings.about.close"),
            command=self.root.destroy,
            font=self._font_body(12, "bold"),
            bg=self._color("accent"),
            fg=self._color("background"),
            activebackground=self._color("accent_glow"),
            activeforeground=self._color("background"),
            relief="flat",
            padx=18,
            pady=10,
            bd=0,
            highlightthickness=0,
        )
        self.about_close_button.pack(anchor="e")

    def _switch_tab(self, key: str):
        self._active_tab = key
        for tab_key, frame in self.tab_content.items():
            if tab_key == key:
                frame.lift()
            else:
                frame.lower()
        for tab_key, (label_key, btn) in self.tab_buttons.items():
            btn.configure(text=t(label_key))
            self._style_segment(btn, tab_key == key, primary=True)

    # --- Theme refresh ---

    def _refresh_theme(self):
        self.root.configure(bg=self._color("background"))
        if hasattr(self, "header"):
            self.header.configure(bg=self._color("background"))
        if hasattr(self, "title_label"):
            self.title_label.configure(text=t("window.settings.title"), fg=self._color("accent"), bg=self._color("background"))
        if hasattr(self, "tab_bar"):
            self.tab_bar.configure(bg=self._color("background"))
        if hasattr(self, "tab_content_holder"):
            self.tab_content_holder.configure(bg=self._color("background"))
        if hasattr(self, "tab_content"):
            for frame in self.tab_content.values():
                frame.configure(bg=self._color("background"))

        for shadow, card in self._cards:
            shadow.configure(bg=self._color("accent_glow"))
            card.configure(
                bg=self._color("surface"),
                highlightbackground=self._color("accent"),
                highlightcolor=self._color("accent"),
            )
            for child in card.winfo_children():
                if isinstance(child, tk.Label):
                    child.configure(bg=self._color("surface"))

        for wrapper in self._entry_wrappers:
            wrapper.configure(bg=self._color("accent_glow"))
        for entry in self._entries:
            entry.configure(bg=self._color("surface_alt"), fg=self._color("text_primary"), insertbackground=self._color("accent"))

        if self.match_toggle is not None:
            self.match_toggle.configure(text=t("settings.language.match_system"))
        if self.notifications_toggle is not None:
            self.notifications_toggle.configure(text=t("settings.general.notifications"))
        if self.no_flash_toggle is not None:
            self.no_flash_toggle.configure(text=t("settings.general.no_flash"))

        if self.language_save_button is not None:
            self.language_save_button.configure(text=t("settings.language.save"))
        if self.general_save_button is not None:
            self.general_save_button.configure(text=t("settings.general.save"))
        if self.about_close_button is not None:
            self.about_close_button.configure(text=t("settings.about.close"))

        for mode_name, button in self._theme_buttons:
            button.configure(text=t("settings.theme.dark") if mode_name == "dark" else t("settings.theme.light"))
            self._style_segment(button, self.mode == mode_name, primary=True)

        for tab_key, (label_key, btn) in self.tab_buttons.items():
            btn.configure(text=t(label_key))
            self._style_segment(btn, tab_key == getattr(self, "_active_tab", "language"), primary=True)

        self._refresh_language_buttons()

        for toggle in self._toggles:
            selected = bool(getattr(toggle, "_variable", tk.BooleanVar(value=False)).get())
            toggle.configure(
                bg=self._color("accent") if selected else self._color("surface_alt"),
                fg=self._color("background") if selected else self._color("text_primary"),
                selectcolor=self._color("accent") if selected else self._color("surface_alt"),
                activebackground=self._color("accent_glow"),
                activeforeground=self._color("background"),
            )

        if hasattr(self, "_about_text"):
            self._about_text.configure(bg=self._color("surface_alt"), fg=self._color("text_primary"))

        self._update_language_preview()

        if hasattr(self, "_active_tab"):
            self._switch_tab(self._active_tab)

    # --- Actions ---

    def _set_theme(self, mode: str):
        self.mode = mode
        self._refresh_theme()

    def _select_language(self, code: str):
        self.language_var.set(code)
        set_language(code)
        self._refresh_language_buttons()
        self._update_language_preview()
        self._refresh_theme()

    def _refresh_language_buttons(self):
        selected_lang = self.language_var.get()
        for code, btn in self._language_buttons:
            btn.configure(text=get_language_label(code))
            self._style_segment(btn, code == selected_lang)

    def _update_language_preview(self):
        for key, label in self.preview_labels.items():
            if key == "notify.session_saved.body":
                label.configure(
                    text=t(
                        key,
                        windows=3,
                        tabs=8,
                        duration=", 120 ms",
                        path="~/sessions/demo.json",
                    )
                )
            else:
                label.configure(text=t(key))

    def _on_save_language(self):
        payload = {
            "language": self.language_var.get(),
            "match_system": self.match_var.get(),
        }
        set_language(payload["language"])
        self._save_settings(payload)
        self._refresh_language_buttons()
        messagebox.showinfo(t("app.title"), t("settings.general.saved"))

    def _on_save_general(self):
        messagebox.showinfo(t("app.title"), t("settings.general.not_implemented"))

    # --- About content ---

    def _about_content(self) -> str:
        mission = (
            "- Precise Brave window/tabs capture with CDP\n"
            "- No-flicker restore via off-screen staging\n"
            "- Cross-platform tray with JSON logging\n"
        )
        features = (
            "• Pixel-perfect window bounds\n"
            "• Ordered tabs with active index\n"
            "• Retries with exponential backoff\n"
            "• Local JSON sessions and logs\n"
        )
        limitations = (
            "• Z-order and macOS Spaces unsupported\n"
            "• chrome:// and brave:// tabs skipped\n"
            "• Active tab detection best-effort\n"
        )
        troubleshooting = (
            "• Check http://127.0.0.1:9222/json/version\n"
            "• Increase BSK_ATTACH_MS for heavy sessions\n"
            "• Ensure Brave runs with --remote-debugging-port\n"
        )
        return (
            f"{t('settings.about.mission')}\n{mission}\n"
            f"{t('settings.about.features')}\n{features}\n"
            f"{t('settings.about.limitations')}\n{limitations}\n"
            f"{t('settings.about.troubleshooting')}\n{troubleshooting}\n"
            f"{t('settings.about.license')}: MIT\n"
        )

    # --- Persistence ---

    def _load_settings(self):
        if not os.path.exists(SETTINGS_PATH):
            return
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception as exc:
            log("warn", "settings.load.failed", error=str(exc))
            return
        language = data.get("language")
        if language and language in available_languages():
            self.language_var.set(language)
            set_language(language)
        self.match_var.set(bool(data.get("match_system", False)))
        self._refresh_language_buttons()
        self._update_language_preview()

    def _save_settings(self, payload: dict):
        try:
            os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
            with open(SETTINGS_PATH, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False, indent=2)
        except Exception as exc:
            log("error", "settings.save.failed", error=str(exc))

    # --- Public API ---

    def run(self):
        log("info", "settings_window.open", python=sys.executable, platform=platform.platform())
        self.root.mainloop()


def main():
    SettingsWindow().run()


if __name__ == "__main__":
    main()
