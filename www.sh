#!/bin/bash

# Environment variables
# - HOST= to specify a different host from the default one
# - PORT= to specify a different port from the default one
# - OPEN= to automatically open the html server in the browser

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

HOST="${HOST:-localhost}"
PORT="${PORT:-8080}"

echo "Using address: 'http://$HOST:$PORT'"

if [[ -v OPEN ]]; then
    {
        sleep 1
        xdg-open "http://$HOST:$PORT"
    } &
fi
if ! python -m http.server -d "$SCRIPT_DIR/html" -b "$HOST" "$PORT" &>/dev/null; then
    echo -n "Unable to launch website, port is probably already in use!"
    if [[ -v OPEN ]]; then
        echo " Opening anyway..."
    else
        echo
    fi
fi
