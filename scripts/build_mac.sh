
#!/usr/bin/env bash
set -euo pipefail
APP_NAME="Brave Session Keeper"
DIST_DIR="dist"
PY_VERSION="${PY_VERSION:-3.10}"
ICON_PNG="app/icon.png"
ICON_ICNS="build/brave-session-keeper.icns"

if ! command -v uv >/dev/null 2>&1; then
  echo "ERROR: 'uv' (https://github.com/astral-sh/uv) is required for this build script." >&2
  exit 1
fi

# Vždy používame uv Python build s podporou shared/framework knižnice (PyInstaller vyžaduje).
uv python install "${PY_VERSION}"
if [ ! -d ".venv" ]; then
  uv venv --python "${PY_VERSION}" .venv
else
  echo "Using existing virtualenv at .venv"
fi

source .venv/bin/activate
UV_PYTHON="$(python -c 'import sys; print(sys.executable)')"

uv pip install --python "${UV_PYTHON}" --upgrade pip
uv pip install --python "${UV_PYTHON}" -r requirements.txt pyinstaller

if [ ! -f "${ICON_PNG}" ]; then
  echo "ERROR: Chýba ikona ${ICON_PNG}." >&2
  exit 1
fi

if ! command -v sips >/dev/null 2>&1 || ! command -v iconutil >/dev/null 2>&1; then
  echo "ERROR: macOS nástroje 'sips' a 'iconutil' musia byť dostupné na konverziu PNG -> ICNS." >&2
  exit 1
fi

mkdir -p "$(dirname "${ICON_ICNS}")"
TMP_ICON_BASE="$(mktemp -d)"
ICONSET_DIR="${TMP_ICON_BASE}/BraveSessionKeeper.iconset"
mkdir -p "${ICONSET_DIR}"

for size in 16 32 128 256 512; do
  sips -z "${size}" "${size}" "${ICON_PNG}" --out "${ICONSET_DIR}/icon_${size}x${size}.png" >/dev/null
  double=$((size * 2))
  sips -z "${double}" "${double}" "${ICON_PNG}" --out "${ICONSET_DIR}/icon_${size}x${size}@2x.png" >/dev/null
done

iconutil -c icns "${ICONSET_DIR}" -o "${ICON_ICNS}"
rm -rf "${TMP_ICON_BASE}"

uv run --python "${UV_PYTHON}" pyinstaller \
  --clean \
  --windowed \
  --noconfirm \
  --name "$APP_NAME" \
  --icon "${ICON_ICNS}" \
  main.py

PLIST="$DIST_DIR/$APP_NAME/$APP_NAME.app/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Add :LSUIElement bool YES" "$PLIST" 2>/dev/null || \
  /usr/libexec/PlistBuddy -c "Set :LSUIElement YES" "$PLIST"

echo "✅ Built: dist/$APP_NAME/$APP_NAME.app"
