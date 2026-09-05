#!/bin/bash

set -euo pipefail

SCRIPT_PATH="$(realpath "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(dirname "$SCRIPT_PATH")"
REQUIREMENTS="$SCRIPT_DIR/requirements.txt"
VENV_DIR="$SCRIPT_DIR/.venv"
VENV_ACTIVATE_BIN="$VENV_DIR/bin/activate"

if [[ -d "$VENV_DIR" ]]; then
    echo "venv directory is already present!"
    exit
elif [[ -e "$VENV_DIR" ]]; then
    echo "venv directory already exists but it's not a directory!"
    exit 1
fi

echo "Creating venv directory..."
python -m venv "$VENV_DIR"

echo "Activating python venv..."
source "$VENV_ACTIVATE_BIN"

echo "Installing dependencies..."
pip install -r "$REQUIREMENTS"
