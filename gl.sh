#!/bin/bash

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

cd "$SCRIPT_DIR"

if [ ! -e "$SCRIPT_DIR/.venv" ]; then
    echo "Initializing venv..."
    "$SCRIPT_DIR/init.sh"
fi
source "$SCRIPT_DIR/.venv/bin/activate"
python -m garmin_local "$@"
