#!/bin/bash

# Environment variables
# - BUILD= will recompile the gl binary

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
GL_BINARY="$SCRIPT_DIR/dist/gl"

function log() {
    echo "$@" >&2
}

if [[ -v BUILD || ! -f "$GL_BINARY" ]]; then
    log "Compiling gl binary..."
    uv run pyinstaller -F "$SCRIPT_DIR/build_scripts/gl.py" --name gl
fi

"$GL_BINARY" "$@"
