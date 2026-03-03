#!/usr/bin/env bash
set -euo pipefail

# test.sh — create venv if needed, install requirements and run pytest
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

PY=""
if [ -f ".venv/bin/python" ]; then
  PY=".venv/bin/python"
elif [ -f ".venv/Scripts/python.exe" ]; then
  PY=".venv/Scripts/python.exe"
else
  echo "Creating virtual environment .venv..."
  python -m venv .venv
  if [ -f ".venv/bin/python" ]; then
    PY=".venv/bin/python"
  else
    PY=".venv/Scripts/python.exe"
  fi
fi

echo "Using Python: $PY"
echo "Installing requirements (may be skipped if already installed)..."
"$PY" -m pip install -r requirements.txt

echo "Running pytest..."
# pass through any args to pytest
"$PY" -m pytest "$@"
