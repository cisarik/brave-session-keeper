
#!/usr/bin/env bash
set -euo pipefail
APP_NAME="Brave Session Keeper"
DIST_DIR="dist"
PY_VERSION="${PY_VERSION:-3.10}"

if ! command -v uv >/dev/null 2>&1; then
  echo "ERROR: 'uv' (https://github.com/astral-sh/uv) is required for this build script." >&2
  exit 1
fi

# Vždy používame uv Python build s podporou shared/framework knižnice (PyInstaller vyžaduje).
uv python install "${PY_VERSION}"
uv venv --python "${PY_VERSION}" .venv

source .venv/bin/activate
UV_PYTHON="$(python -c 'import sys; print(sys.executable)')"

uv pip install --python "${UV_PYTHON}" --upgrade pip
uv pip install --python "${UV_PYTHON}" -r requirements.txt pyinstaller

uv run --python "${UV_PYTHON}" pyinstaller \
  --clean \
  --windowed \
  --noconfirm \
  --name "$APP_NAME" \
  --icon app/icon.png \
  main.py

PLIST="$DIST_DIR/$APP_NAME/$APP_NAME.app/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Add :LSUIElement bool YES" "$PLIST" 2>/dev/null || \
  /usr/libexec/PlistBuddy -c "Set :LSUIElement YES" "$PLIST"

echo "✅ Built: dist/$APP_NAME/$APP_NAME.app"
