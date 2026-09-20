#!/bin/bash

set -euo pipefail

# environment variables
TARGET_DIR="$(realpath -- "$1")"
ARCHIVE_NAME="wellness.zip"
TMP_DIR="$(mktemp -d)"
TMP_FILE="$TMP_DIR/$ARCHIVE_NAME"
REMOTE_DIR="/my-files"
REMOTE_PATH="$REMOTE_DIR/$ARCHIVE_NAME"

function exists() {
    command -v "$1" &>/dev/null
}
function required_deps() {
    for i in "$@"; do
        if ! exists "$i"; then
            echo "Missing required dependency: $i"
            exit 1
        fi
    done
}

# assert required dependencies
required_deps proton-drive

if [[ ! -d "$TARGET_DIR" ]]; then
    echo "Not a directory: $1"
    exit 1
fi

# create archive
(
    cd -- "$(dirname -- "$TARGET_DIR")" || exit 1
    echo "- compressing directory..."
    zip -qr "$TMP_DIR/$ARCHIVE_NAME" "$(basename -- "$TARGET_DIR")"
)

# handle proton-drive trash
echo "- listing proton drive trash:"
proton-drive filesystem list /trash
echo -n "Do you really want to cleanup trash? [y/n] "
if read -r answer && [[ "$answer" == "y" ]] ; then
    echo "- clearing up proton drive trash to avoid accumulation..."
    proton-drive filesystem empty-trash
fi

# send to proton-drive
echo "- sending to trash old proton backup if it exists..."
proton-drive filesystem trash "$REMOTE_PATH" || true
echo "- uploading newly created backup..."
proton-drive filesystem upload "$TMP_FILE" "$REMOTE_DIR"

# cleanup
rm -rf "$TMP_DIR"
