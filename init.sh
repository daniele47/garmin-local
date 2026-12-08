#!/usr/bin/env bash

set -e

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"

if [[ ! -d "$VENV_DIR" ]]; then
    python3 -m venv "$VENV_DIR"
fi

. "$VENV_DIR/bin/activate"

pip install -r "$SCRIPT_DIR/requirements.txt"
pip install -e "$SCRIPT_DIR"
