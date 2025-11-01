
#!/usr/bin/env bash
set -euo pipefail
APP_NAME="brave-session-keeper"

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt pyinstaller

pyinstaller --clean --noconfirm --windowed       --name "$APP_NAME"       --icon app/icon.png       main.py

echo "✅ Built: dist/$APP_NAME"
echo "Note: Some desktops may require libappindicator for tray icons."
