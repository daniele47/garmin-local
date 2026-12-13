#!/bin/bash

set -e

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VENDOR_DIR="$SCRIPT_DIR/vendor"

# assert dependencies exist
for dep in npm; do
    if ! command -v "$dep" &>/dev/null; then
        echo "Missing dependency: $dep"
        exit 1
    fi
done

# create temporary npm directory
TMPDIR="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
(
    cd "$TMPDIR"
    echo "- Initializing npm environment..."
    npm init -y >/dev/null
    echo "- Installing dependencies..."
    npm install --no-audit --no-fund echarts tabulator-tables
    echo "- Installed:"
    npm ls --depth=0 --json | node -e 'const d=JSON.parse(require("fs").readFileSync(0,"utf8"));for(const[k,v]of Object.entries(d.dependencies||{}))console.log(`  ${k}@${v.version}`)'
)

# TODO: npx retire
