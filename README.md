
# Brave Session Keeper v0.2.1

Save and restore **complete Brave Browser sessions** with pixel-perfect window positions and all tabs — **without visible flicker** — powered by the Chrome DevTools Protocol (CDP). Built for ultrawide and multi‑monitor setups.

## Why?
Native session restore doesn’t reliably place windows back to their exact coordinates on complex layouts. This app captures **window bounds** and **tab lists** per window and restores them precisely later.

## Features
- **Precise layout restore:** `Browser.getWindowBounds` / `Browser.setWindowBounds` round‑trip.
- **No flicker restore:** windows are staged off‑screen while tabs are created, then moved to final bounds.
- **Cross‑platform:** macOS (primary), Linux/Windows (Quick Save/Restore works now; OS pickers coming).
- **Tray app:** Launch Brave w/ CDP, Quick Save, Quick Restore, Save/Restore (macOS), Open Log File.
- **Robustness:** JSON‑line logging, timeouts, retries with backoff, tiny sleeps around attach/eval/detach.
- **Localization:** English by default with Slovak translation (`BSK_LANG=sk`), reusable for future UI.
- **Privacy‑friendly:** Only talks to local CDP (`127.0.0.1:<port>`). Session files are local JSON.

## How it works
- Enumerates page targets: `Target.getTargets` → filter `type=="page"`.
- Maps tabs to windows: `Browser.getWindowForTarget`.
- Reads geometry: `Browser.getWindowBounds` (pixel coordinates).
- Heuristic active tab detection via `document.visibilityState` in the focused window.
- Restores by creating a new window off‑screen, adding tabs, then applying saved bounds.

## Install
- Require: Python 3.10+, Brave Browser, and [uv](https://github.com/astral-sh/uv).
- Provision the toolchain (uv ensures macOS builds get a framework-enabled Python):
  ```bash
  # Install uv (see https://docs.astral.sh/uv/getting-started/ for other options)
  curl -LsSf https://astral.sh/uv/install.sh | sh

  # Install the desired Python and create the virtualenv
  uv python install 3.10
  uv venv --python 3.10 .venv

  # Activate and install dependencies with uv pip
  source .venv/bin/activate
  uv pip install --python $(which python) -r requirements.txt
  ```

## Usage
1. **Start Brave with CDP** (pick one):
   ```bash
   # macOS
   /Applications/Brave\ Browser.app/Contents/MacOS/Brave\ Browser --remote-debugging-port=9222

   # Linux
   brave --remote-debugging-port=9222

   # Windows (PowerShell or Run…)
   "C:\\Program Files\\BraveSoftware\\Brave-Browser\\Application\\brave.exe" --remote-debugging-port=9222
   ```
2. **Run the tray app** (dev mode):
   ```bash
   # macOS
   ./scripts/run_dev_mac.sh
   # Linux
   ./scripts/run_dev_linux.sh
   # Windows
   scripts\run_dev_windows.bat
   ```
3. Use the tray menu:
   - **Brave Session Keeper:** opens the Matrix Dark Forest settings window (Language, General, About).
   - **Show Version Info:** logs OS/Python info.
   - **Spustiť Brave s CDP:** convenience launcher.
   - **Quick Save (default):** saves to `~/BraveSessionKeeper/sessions/last.json`.
   - **Quick Restore (last):** restores from the same file (no flicker).
   - **Uložiť session…** / **Obnoviť session…**: interactive (macOS AppleScript).
   - **Open Log File:** opens `~/BraveSessionKeeper/logs/brave-keeper.log`.

## Build
- **macOS (bundle, hidden Dock icon):** `build_mac.sh` requires `uv` and will automatically download a framework-enabled Python if missing. The script also converts `app/icon.png` to `.icns` via `sips`/`iconutil` before running PyInstaller.
  ```bash
  ./scripts/build_mac.sh
  open "dist/Brave Session Keeper/Brave Session Keeper.app"
  ```
- **Linux (GUI binary):**
  ```bash
  ./scripts/build_linux.sh
  ./dist/brave-session-keeper
  ```
- **Windows (GUI EXE):**
  ```powershell
  scripts\build_windows.ps1
  dist\BraveSessionKeeper\BraveSessionKeeper.exe
  ```

## Configuration
- CDP host/port: `app/config.py` → `CDP_HOST`, `CDP_PORT` (default `127.0.0.1:9222`).
- Multiple Brave processes (multi‑CDP): set `BSK_PORTS` (e.g. `9222,9223`) or `BSK_ENDPOINTS` (e.g. `127.0.0.1:9222,127.0.0.1:9223`). The saver tags each window with its source endpoint and the restorer connects to each endpoint accordingly.
- Interface language: `BSK_LANG` env var (`en` default, `sk` available).
- RPC timeout: `CDP_RPC_TIMEOUT` (default 3.0s).
- Retry/backoff: `MAX_RETRIES=3`, `RETRY_BACKOFF_MS_BASE=50`.
- Attach micro‑sleep: `ATTACH_BACKOFF_MS` (default 20ms) or env var `BSK_ATTACH_MS` (int ms).
- Paths: Sessions at `~/BraveSessionKeeper/sessions`, logs at `~/BraveSessionKeeper/logs`.

## Security & Privacy
- Connects only to local CDP (`http://127.0.0.1:<port>`).
- Saved session JSON contains visited URLs; stored locally only.

## Limitations
- Z‑order and macOS Spaces aren’t controlled by CDP.
- Linux virtual desktops/workspaces aren’t controlled by CDP. On KDE Wayland, use KWin “Window Rules” to pin a given Brave instance to a specific virtual desktop/screen. Running separate Brave processes per workspace helps combine with rules.
- Only `http(s)` tabs are saved (ignores `chrome://`, `brave://`, `about:blank`).
- Background windows’ active tab is inferred best‑effort.
- On Wayland, some compositors may ignore explicit pixel positions. If you need exact placement, consider running Brave under XWayland (e.g., `--ozone-platform=x11`) or rely on KWin rules for screen/desktop placement.

## Troubleshooting
- **Check CDP availability:** open `http://127.0.0.1:9222/json/version` in a browser; should show `webSocketDebuggerUrl`.
- **macOS crash in older builds:** `macOS 26 (2600) required...` came from GUI/Tk calls in worker threads. v0.2.1 uses AppleScript dialogs on the main tray thread.
- **Freeze on Save:** too many pages open; v0.2.1 adds timeouts, retries and micro-sleeps. Reduce tabs or increase `BSK_ATTACH_MS` if needed.
- **PyInstaller says "Python was built without a shared library":** ensure `uv` installed a framework-enabled Python via `uv python install 3.10` before running `scripts/build_mac.sh`.

## Design Reference
- The Matrix Dark Forest visual system (colors, typography, tab layout) lives in [docs/theme.md](docs/theme.md) with matching tokens in `app/theme.py`.

## JSON Schema
```json
{
  "createdAt": 1730486400,
  "windows": [{"browser":{"host":"127.0.0.1","port":9222},
               "bounds":{"left":100,"top":80,"width":1600,"height":900,"windowState":"normal"},
               "tabs":[{"url":"https://example.com","title":"Example"}],
               "activeTabIndex":1}]
}
```

Notes:
- The `browser` object on each window is optional and added when saving from multiple endpoints; older files without it still restore (defaulting to the configured CDP host/port).

## Multi‑process example (Linux/KDE)
Launch two Brave instances with separate profiles and ports, then let the app save/restore across both by exporting `BSK_PORTS`:

```bash
# Workspace 1
brave --user-data-dir=$HOME/.config/BraveWS1 --remote-debugging-port=9222 &

# Workspace 2
brave --user-data-dir=$HOME/.config/BraveWS2 --remote-debugging-port=9223 &

export BSK_PORTS=9222,9223
./scripts/run_dev_linux.sh
```

Tip (KDE Wayland): set KWin Window Rules to place each instance to a specific virtual desktop/screen so restored windows land on the intended workspace.

## License
MIT — see [LICENSE](LICENSE).

## Changelog
- **0.2.1**
  - Production‑ready README/AGENTS.
  - Version info menu; env override `BSK_ATTACH_MS`.
  - Minor logging polish.
- **0.2.0**
  - No‑flicker restore, AppleScript dialogs on macOS, Quick Save/Restore, retries/backoff, JSON logging.
