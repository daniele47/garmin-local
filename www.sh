#!/bin/bash

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

xdg-open "http://localhost:8080" &
python -m http.server -d "$SCRIPT_DIR/gui" -b localhost 8080
