
$ErrorActionPreference = "Stop"
$APP_NAME = "BraveSessionKeeper"

python -m venv .venv
.venv\Scripts\pip.exe install --upgrade pip
.venv\Scripts\pip.exe install -r requirements.txt pyinstaller

.venv\Scripts\pyinstaller.exe --clean --noconfirm --noconsole `
  --name $APP_NAME `
  --icon app\icon.png `
  main.py

Write-Host "✅ Built: dist\$APP_NAME\$APP_NAME.exe"
