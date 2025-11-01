
# AGENTS.md — Brave Session Keeper (v0.2.1)

**Mission.** Manage Brave Browser sessions as *first-class state*:
- capture **all windows**, precise **pixel bounds** (`left/top/width/height` + `windowState`), and **ordered tabs** per window,
- later **restore exactly the same layout** (ultrawide / multi‑monitor friendly),
- with **no visible flicker**,
- using only **Chrome DevTools Protocol (CDP)** over `127.0.0.1:<port>`.

Primary platform: **macOS**. Linux/Windows supported for Quick Save/Restore (interactive pickers are planned).

---

## 1) Architecture

```
app/
  config.py          # constants (CDP host/port, timeouts/retries, default paths, off-screen bounds)
  cdp_ws.py          # minimal WebSocket + CDP JSON-RPC client (stdlib only)
  i18n.py            # jednoduchá i18n vrstva (EN default, SK preklady)
  session_manager.py # save_session() / restore_session(no_flash) + retries/backoff + logging
  os_helpers.py      # per-OS dialogs/notifications (macOS via osascript), open-file helper
  logger.py          # JSON-lines logger to ~/BraveSessionKeeper/logs/brave-keeper.log
  theme.py           # Matrix Dark Forest dizajn tokeny (dark/light)
  settings_window.py # tkinter okno s tabmi Language/General/About, matrix téma
  tray_app.py        # tray UI (pystray): Launch CDP, Quick Save/Restore, Save/Restore (macOS), Open Log
scripts/
  build_mac.sh       # PyInstaller app bundle (uv-provisioned Python, icon PNG→ICNS, LSUIElement to hide Dock)
  build_linux.sh     # PyInstaller GUI build
  build_windows.ps1  # PyInstaller EXE build
  run_dev_*.{sh,bat} # dev runners
README.md            # user docs (EN)
AGENTS.md            # this file (EN)
```

**Design rules**
- CDP client is **pure Python** (stdlib only).
- **No GUI calls in worker threads**. On macOS we use **AppleScript** (`osascript`) from the tray/main thread.
- Long CDP operations run in **workers**; tray remains responsive.
- **Append‑only JSON logs** for all operations.

---

## 2) Runtime

- Python ≥ 3.10; Brave started with `--remote-debugging-port=9222` (or configured port).
- Use [`uv`](https://github.com/astral-sh/uv) to install/manage Python (macOS build requires framework-enabled CPython; `build_mac.sh` bootstraps via uv).
- Local CDP only (`127.0.0.1`).

---

## 3) Configuration

`app/config.py`:
- `CDP_HOST="127.0.0.1"`, `CDP_PORT=9222`
- `CDP_RPC_TIMEOUT=3.0`
- `ATTACH_BACKOFF_MS=int(os.environ.get("BSK_ATTACH_MS", "20"))`
- `MAX_RETRIES=3`, `RETRY_BACKOFF_MS_BASE=50`
- `LANGUAGE=os.environ.get("BSK_LANG","en")` (fallback v i18n)
- `DEFAULT_SESSIONS_DIR=~/BraveSessionKeeper/sessions`
- `LOG_FILE=~/BraveSessionKeeper/logs/brave-keeper.log`
- Off-screen staging: `OFFSCREEN_LEFT=-50000`, `OFFSCREEN_TOP=-50000`, `OFFSCREEN_W/H=100`

---

## 4) Session JSON Schema

```json
{
  "createdAt": 1730486400,
  "windows": [
    {
      "bounds": { "left": 120, "top": 80, "width": 1600, "height": 900, "windowState": "normal" },
      "tabs":   [ { "url": "https://example.com", "title": "Example" } ],
      "activeTabIndex": 1
    }
  ]
}
```

- Only `http(s)` tabs are saved. `chrome://`, `brave://`, `about:blank` are ignored.
- `activeTabIndex`: best‑effort via `document.visibilityState` in the focused window.

---

## 5) CDP Operations

**Used methods:**
- `Target.getTargets`
- `Browser.getWindowForTarget`
- `Browser.getWindowBounds` / `Browser.setWindowBounds`
- `Target.createTarget`
- `Target.attachToTarget` / `Target.detachFromTarget` (with `flatten=true`)
- `Page.bringToFront`
- `Runtime.evaluate`

### Save
1. `Target.getTargets` → `type=="page"`.
2. Map tabs to windows (`Browser.getWindowForTarget`), read bounds (`Browser.getWindowBounds`).
3. Detect active tab in focused window via `visibilityState` (attach/eval/detach).
4. Persist `{bounds, tabs, activeTabIndex?}` per window.

### Restore (no flicker)
1. `Target.createTarget(url, newWindow=true, background=true)` (fallback to fg if bg unsupported).
2. Resolve `windowId` → move the window **off‑screen** (`Browser.setWindowBounds`).
3. Bring off‑screen window to front (`Page.bringToFront`) to route subsequent tabs to it.
4. Create remaining tabs (prefer background).
5. Apply final bounds (`Browser.setWindowBounds`). Do **not** force global focus at the end.

---

## 6) Threading & UI

- Tray callbacks (main thread) may show **AppleScript** dialogs/notifications (macOS).
- Save/Restore run in **daemon threads**; they never call GUI.
- Linux/Windows: Quick Save/Restore is supported; interactive pickers are **planned** (zenity/PowerShell).

---

## 7) Logging

- JSON‑lines (`~/BraveSessionKeeper/logs/brave-keeper.log`).
- Common fields: `ts`, `level`, `msg`, `thread` + context (`fn`, `ms`, `attempt`, `url`, `windowId`…).
- `logger.log_platform_info()` runs at tray start and via “Show Version Info”.

---

## 8) Error Handling

- All CDP calls wrapped in `_retry()` with exponential backoff (50/100/200 ms).
- `CDP_RPC_TIMEOUT=3.0s` per call.
- Micro‑sleep after attach/eval/detach to reduce pressure.

---

## 9) Platform Notes

- **macOS:** AppleScript dialogs, LSUIElement in app bundle to keep only a menu bar icon.
- **Linux:** Some DEs need `libappindicator` for tray icons.
- **Windows:** Use bundled EXE; dialogs will be added via PowerShell Forms.

---

## 10) Roadmap

- Diagnostics menu (done in 0.2.1): OS/Python info.
- Env override `BSK_ATTACH_MS` (done in 0.2.1).
- Metrics summary after save/restore (next).
- Interactive pickers for Linux/Windows (zenity/PowerShell Forms).
- Named quick sessions (`~/BraveSessionKeeper/sessions/<name>.json`).

---

## 11) Public API

- `session_manager.save_session(out_path: str) -> str`
- `session_manager.restore_session(in_path: str, no_flash: bool=True) -> bool`

---

## 12) Conventions

- Comments in **Slovak**, user docs in **English**.
- UI dizajn referencie: `docs/theme.md` + `app/theme.py` (Matrix Dark Forest, dark/light toggle).
- Standard lib only for CDP client.
- **Conventional Commits**:
  - `feat(logging): add JSON-line logger`
  - `perf(cdp): add retries with backoff`
  - `fix(restore): correct Page.bringToFront invocation`
  - `feat(ui): AppleScript dialogs on macOS`
