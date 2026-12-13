#!/bin/bash

set -e

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

# assert dependencies exist
for dep in npm; do
    if ! command -v "$dep" &>/dev/null; then
        echo "Missing dependency: $dep"
        exit 1
    fi
done

# create temporary npm directory
TMPDIR="$(mktemp -d)"
trap 'rm -rf "$TMPDIR"' EXIT
(
    cd "$TMPDIR"
    echo "- Initializing npm environment..."
    printf '%s\n' \
        '{' \
        '  "name": "wellness-visualizer",' \
        '  "version": "1.0.0",' \
        '  "private": true' \
        '}' \
        >package.json
    echo "- Installing dependencies..."
    npm install --no-audit --no-fund echarts tabulator-tables leaflet
    echo "- Installed:"
    npm ls --depth=0 --json | node -e 'const d=JSON.parse(require("fs").readFileSync(0,"utf8"));for(const[k,v]of Object.entries(d.dependencies||{}))console.log(`  ${k}@${v.version}`)'
)

# copy files from tmp install into vendor/
rm -rf "$SCRIPT_DIR/vendor"
mkdir -p "$SCRIPT_DIR/vendor/echarts" "$SCRIPT_DIR/vendor/tabulator" "$SCRIPT_DIR/vendor/leaflet"
cp "$TMPDIR/node_modules/echarts/dist/echarts.esm.min.js" "$SCRIPT_DIR/vendor/echarts/echarts.esm.min.js"
cp "$TMPDIR/node_modules/tabulator-tables/dist/js/tabulator_esm.min.mjs" "$SCRIPT_DIR/vendor/tabulator/tabulator.esm.min.js"
cp "$TMPDIR/node_modules/tabulator-tables/dist/css/tabulator_midnight.min.css" "$SCRIPT_DIR/vendor/tabulator/tabulator_midnight.css"
cp "$TMPDIR/node_modules/leaflet/dist/leaflet.js" "$SCRIPT_DIR/vendor/leaflet/leaflet.js"
cp "$TMPDIR/node_modules/leaflet/dist/leaflet.css" "$SCRIPT_DIR/vendor/leaflet/leaflet.css"
cp -r "$TMPDIR/node_modules/leaflet/dist/images" "$SCRIPT_DIR/vendor/leaflet/images"

# copy package.json
cp "$TMPDIR/package.json" "$SCRIPT_DIR/vendor/package.json"

# scan for vulnerabilities
echo "- Scanning vendor/ for known vulnerabilities..."
npx --yes retire --path "$SCRIPT_DIR/vendor" --outputformat text || true
