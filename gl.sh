#!/bin/bash

set -euo pipefail

# Environment variables
# - BUILD= will recompile the gl binary
# - DEBUG= will use `uv run` instead of using compiled binary

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
GL_BINARY="$SCRIPT_DIR/dist/gl"

function log() {
    echo -e "$*\e[0m" >&2
}

if [[ -v DEBUG ]]; then
    UV_PROJECT="$SCRIPT_DIR" uv run gl "$@"
    exit 0
fi

if [[ -v BUILD || ! -f "$GL_BINARY" ]]; then
    log "\n----------------------------------Compiling...----------------------------------\n"
    (
        cd "$SCRIPT_DIR" &&
            uv run pyinstaller -F "$SCRIPT_DIR/build_scripts/gl.py" --name gl --specpath "$SCRIPT_DIR/build/specs" --add-data "$SCRIPT_DIR/data:data"
    )
    if [[ "$#" -eq 0 ]]; then exit 0; fi
    log "\n----------------------------------Executing...----------------------------------\n"
else
    updated_files="$(find "$SCRIPT_DIR/src" "$SCRIPT_DIR/build_scripts" "$SCRIPT_DIR/pyproject.toml" -type f -newer "$GL_BINARY" -print 2>/dev/null | sed 's/^/- /')"
    if [[ -n "$updated_files" ]]; then
        log "\e[1;33mWARNING: gl binary is older than these files (run 'BUILD= $0' to recompile):\n$updated_files\n"
    fi
fi

"$GL_BINARY" "$@"
