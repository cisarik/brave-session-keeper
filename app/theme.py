# -*- coding: utf-8 -*-
# Slovenské komentáre — centrálna definícia Matrix Dark Forest témy

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class Palette:
    """Hex farby pre daný režim."""
    background: str
    surface: str
    surface_alt: str
    accent: str
    accent_glow: str
    text_primary: str
    text_secondary: str
    text_muted: str
    border: str
    success: str
    warn: str
    error: str


PALETTES: Dict[str, Palette] = {
    "dark": Palette(
        background="#08110d",      # hlavné pozadie (tmavý les)
        surface="#0f1c15",         # povrch panelov
        surface_alt="#152820",     # zvýraznené plochy
        accent="#4bff87",          # Matrix zelená
        accent_glow="#1f7a46",     # jemný glow
        text_primary="#dcffe8",    # hlavný text
        text_secondary="#9adbb4",  # sekundárny text
        text_muted="#5a8668",      # utlmené popisky
        border="#1c3a2c",          # deliace čiary
        success="#4bff87",
        warn="#ffd060",
        error="#ff6b6b",
    ),
    "light": Palette(
        background="#f4fff4",
        surface="#e1f4e5",
        surface_alt="#d1ebd9",
        accent="#157a2d",
        accent_glow="#6ed18a",
        text_primary="#103c1f",
        text_secondary="#2f7047",
        text_muted="#6a8d7b",
        border="#b6d1be",
        success="#157a2d",
        warn="#d18500",
        error="#c0392b",
    ),
}


TYPOGRAPHY = {
    "heading": {"family": "IBM Plex Sans", "weight": 600, "size": 18},
    "body": {"family": "IBM Plex Sans", "weight": 400, "size": 14},
    "mono": {"family": "JetBrains Mono", "weight": 400, "size": 13},
}

ELEVATION = {
    "card": {"shadow": "0px 12px 40px rgba(0, 30, 12, 0.35)"},
    "panel": {"shadow": "0px 6px 24px rgba(0, 30, 12, 0.28)"},
}

RADIUS = {
    "small": 6,
    "medium": 12,
    "large": 20,
}

SPACING = {
    "xs": 4,
    "sm": 8,
    "md": 16,
    "lg": 24,
    "xl": 32,
}


def get_palette(mode: str = "dark") -> Palette:
    """Vráti paletu podľa režimu; fallback na 'dark'."""
    return PALETTES.get(mode, PALETTES["dark"])


def theme_token(mode: str = "dark") -> Dict[str, object]:
    """Vráti zjednotený slovník tokenov (pre potenciálne GUI knižnice)."""
    palette = get_palette(mode)
    return {
        "name": "Matrix Dark Forest",
        "mode": mode,
        "colors": palette.__dict__,
        "typography": TYPOGRAPHY,
        "elevation": ELEVATION,
        "radius": RADIUS,
        "spacing": SPACING,
    }
