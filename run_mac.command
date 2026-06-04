#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

PYTHON_BIN="${PYTHON:-python3}"
if [ ! -x ".venv/bin/python" ]; then
  echo "Creating Python virtual environment..."
  "$PYTHON_BIN" -m venv .venv
fi

echo "Installing/checking dependencies..."
".venv/bin/python" -m pip install -r requirements.txt

echo
".venv/bin/python" -m traffic_card_parser.cli

echo
read -r -p "Press Enter to exit..."
