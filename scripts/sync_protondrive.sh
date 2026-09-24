#!/bin/bash

set -euo pipefail

# environment variables
TARGET_DIR="$(realpath -- "$1")"
DIRNAME="wellness"
ARCHIVE_NAME="$DIRNAME.zip"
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
required_deps proton-drive zip unzip git

if [[ ! -d "$TARGET_DIR" ]]; then
    echo -n "Directory missing. Do you want to download into '$TARGET_DIR'? [y/n] "
    if ! read -r answer || [[ "$answer" != "y" ]]; then
        exit
    fi
    echo "- downloading archive..."
    proton-drive filesystem download "$REMOTE_PATH" "$TMP_DIR"
    (
        echo "- uncompressing downloaded archive..."
        cd -- "$TMP_DIR"
        unzip -q "$ARCHIVE_NAME"

        echo "- moving unpacked directory into '$TARGET_DIR'..."
        mv "$TMP_DIR/$DIRNAME" "$TARGET_DIR"

        echo "- creating and initializing git repository in '$TARGET_DIR'..."
        cd "$TARGET_DIR"
        git init
        git add .
        git commit -q -m init
    )
    exit
else
    echo -n "Do you really want to compress and sync directory '$TARGET_DIR'? [y/n] "
    if ! read -r answer || [[ "$answer" != "y" ]]; then
        exit
    fi
fi

# create archive
(
    echo "- copying directory to standardize the internal structure of the archive..."
    mkdir -p -- "$TMP_DIR/$DIRNAME"
    cp -a -- "$TARGET_DIR"/. "$TMP_DIR/$DIRNAME/"

    echo "- removing .git directory from directory..."
    rm -rf "$TMP_DIR/$DIRNAME/.git"

    cd -- "$TMP_DIR"
    echo "- compressing directory..."
    zip -qr "$TMP_FILE" wellness
)

# handle proton-drive trash
echo "- listing proton drive trash:"
proton-drive filesystem list /trash
echo -n "Do you really want to cleanup trash? [y/n] "
if read -r answer && [[ "$answer" == "y" ]]; then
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
