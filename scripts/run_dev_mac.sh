
#!/usr/bin/env bash
set -euo pipefail

if ! command -v uv >/dev/null 2>&1; then
  echo "ERROR: 'uv' je potrebný na spustenie dev režimu. Inštalácia: https://github.com/astral-sh/uv" >&2
  exit 1
fi

PY_VERSION="${PY_VERSION:-3.10}"
uv python install "${PY_VERSION}"

if [ ! -d ".venv" ]; then
  uv venv --python "${PY_VERSION}" .venv
else
  echo "Using existing virtualenv at .venv"
fi

source .venv/bin/activate
UV_PYTHON="$(python -c 'import sys; print(sys.executable)')"

uv pip install --python "${UV_PYTHON}" --upgrade pip
uv pip install --python "${UV_PYTHON}" -r requirements.txt

uv run --python "${UV_PYTHON}" python main.py
