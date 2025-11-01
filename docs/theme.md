# Brave Session Keeper — Matrix Dark Forest UI System

This document defines the visual language and core screens for the forthcoming Brave Session Keeper desktop windowing experience. The goal is to translate the project’s “no flicker, pixel-perfect” mission into an interface that feels cinematic, deliberate, and legible across dark and light environments.

## 1. Theme Overview

- **Theme name:** Matrix Dark Forest
- **Mood:** calm hacker lab — deep greens, soft glows, precise typography.
- **Usage:** shared across the settings window, diagnostics panes, future session browsers.
- **Modes:** dark (default), light (accessible/high-contrast fallback). Users can toggle live.

### 1.1 Color Palette (hex)

| Token | Dark | Light | Notes |
| --- | --- | --- | --- |
| Background | `#08110d` | `#f4fff4` | global window backdrop |
| Surface | `#0f1c15` | `#e1f4e5` | cards, tabs |
| Surface Alt | `#152820` | `#d1ebd9` | hover/selected |
| Accent | `#4bff87` | `#157a2d` | primary actions, focus rings |
| Accent Glow | `#1f7a46` | `#6ed18a` | subtle ambient lighting |
| Text Primary | `#dcffe8` | `#103c1f` | key copy |
| Text Secondary | `#9adbb4` | `#2f7047` | helper copy |
| Text Muted | `#5a8668` | `#6a8d7b` | placeholder, metadata |
| Border | `#1c3a2c` | `#b6d1be` | outlines, dividers |
| Success | `#4bff87` | `#157a2d` | confirmations |
| Warn | `#ffd060` | `#d18500` | caution |
| Error | `#ff6b6b` | `#c0392b` | destructive |

### 1.2 Typography

- **Primary:** IBM Plex Sans (18 pt headings, 14 pt body).
- **Monospace:** JetBrains Mono (13 pt) for CDP ports, file paths, JSON snippets.
- **Style:** generous letter-spacing, uppercase tab labels, numeric data aligned.

### 1.3 Components & Motifs

- Rounded corners (`12 px`) with inner glow on focus.
- Ambient neon gradients for critical CTAs (Save, Restore).
- Thin grid lines (`1 px`) referencing circuit boards.
- Animated particle shimmer on hover (optional, performance-guarded).

## 2. Settings Window Layout

### 2.1 Shell

- **Title bar:** “Brave Session Keeper” with subtle accent underline.
- **Theme toggle:** segmented control (Dark / Light) in upper-right corner.
- **Status strip:** bottom bar showing CDP connection status, last session time stamp.
- **Architecture:** tabbed navigation (“Language”, “General”, “About”) with keyboard shortcuts (`⌘1`, `⌘2`, `⌘3` on macOS).

### 2.2 Tab — Language

Purpose: centralize internationalization for tray messages and future windows.

Controls:

1. **Interface Language** combobox (English default, Slovak available). Each row shows language name plus localized self-name (e.g., “English — English”, “Slovenčina — Slovak”).
2. **Match System Setting** toggle. When enabled, auto-picks the OS locale on launch (falls back to English if unsupported).
3. **Preview Panel** showing how menu items and notifications render in the chosen language (“Quick Save”, notification title/body).
4. **Restart Tray Reminder** info banner reminding the user that language changes impact the tray icon (until live-switching lands).
5. **Save Language Preference** button (writes to future settings JSON).

### 2.3 Tab — General

Purpose: expose the most relevant runtime knobs discovered from the codebase.

Sections:

#### Session Capture
- **CDP Host / Port** (`127.0.0.1 / 9222` default).
- **Attach Micro-sleep** slider (5 ms – 200 ms, default 20 ms) with helper text referencing heavy-session troubleshooting.
- **Max Retries** spinner (1 – 6, default 3) plus exponential backoff preview (`50/100/200 ms`, etc.).
- **RPC Timeout** numeric field (seconds, default 3.0).

#### Restore Behaviour
- **No Flicker Restore** toggle (enabled by default).
- **Off-screen staging bounds** quick summary (read-only) with “Explain” link that opens docs.

#### Storage & Logging
- **Sessions Directory** file picker pointing at `~/BraveSessionKeeper/sessions`.
- **Log File Location** quick open button for `~/BraveSessionKeeper/logs/brave-keeper.log`.
- **Notification Summaries** toggle to enable/disable post action pop-ups.

Each section card uses the Matrix glow accent on hover, with inline validation and tooltips referencing the relevant environment variables (`BSK_PORT`, `BSK_ATTACH_MS`, `BSK_MAX_RETRIES`, `BSK_RPC_TIMEOUT`, etc.).

### 2.4 Tab — About

Content derived from the README:

- **Mission statement:** pixel-perfect, no-flicker session restore.
- **Key Features list:** precise window & tab capture, cross-platform tray app, JSON logging, retries/backoff, privacy (local CDP only).
- **Quick Start snippet:** how to launch Brave with `--remote-debugging-port`, run dev scripts, open Quick Save/Restore.
- **Limitations:** Z-order, macOS Spaces, ignored URLs (`chrome://`, `brave://`, `about:blank`).
- **Troubleshooting pointers:** CDP availability URL, freeze on save guidance.
- **License:** MIT with link to the `LICENSE` file.
- **Version panel:** display `VERSION` file content plus `logger.log_platform_info` blurb.

The About tab doubles as a pattern library: separators, link styles, and code blocks here define styling for future contextual help.

## 3. Interaction Patterns

- **Dark/Light switch:** instant theme swap using tokens from `app/theme.py`.
- **Command palette (future):** `⌘K` opens a modal referencing the same palette.
- **Animation guidelines:** transitions capped at 180 ms with `ease-out` curves; respect reduced-motion OS preference.
- **Accessibility:** AA contrast minimum (`4.5:1`) maintained in both modes; keyboard focus rings use `accent` with `accent_glow` soft halo.

## 4. Integration Notes

- Token source of truth lives in `app/theme.py` (Python dictionaries) for reuse by any GUI stack (PyQt, Toga, web wrappers).
- When the tray app gains a settings window, load tokens dynamically to support live switching and cross-platform consistency.
- The “Language” tab will bind directly to the localization module (`app/i18n.py`); the “General” tab writes to env-backed settings, falling back to the config defaults.
- About content pulls from README sections — automate extraction to keep it fresh (future enhancement).

## 5. Next Steps

1. Implement a cross-platform window shell (likely PyQt or custom webview) respecting the theme tokens.
2. Wire the language combobox to `set_language` and rebuild tray/menu text on the fly.
3. Persist user preferences (JSON in `~/BraveSessionKeeper/settings.json`) to harmonize CLI, tray, and future windows.
4. Extend the theme tokens with semantic roles (e.g., `color.success.bg`) as new layouts emerge.

This theme specification should be treated as the canonical reference for all Brave Session Keeper UI work going forward.

