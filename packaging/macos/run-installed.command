#!/usr/bin/env bash
set -euo pipefail

cd "$HOME/Desktop"
"/Applications/Traffic Card Info Parser/TrafficCardParser"

echo
read -r -p "Press Enter to close..."
