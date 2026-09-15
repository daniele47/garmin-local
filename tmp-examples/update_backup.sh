#!/bin/bash

set -e

function exists() {
    command -v "$1" &>/dev/null
}

function prompt() {
    echo -n "$1 [y/n] ? "
    read -r answer
    if [[ "$answer" != "y" ]]; then
        echo "Quitting..."
        exit
    fi
}

# validate input
if [[ $# -ne 2 ]]; then
    echo "Invalid amount of args: <source_directory> <destination_directory>"
    exit 1
fi
SRC_DIR="$1"
DST_DIR="$2"
if ! [[ -d "$SRC_DIR" ]]; then
    echo "Source argument ($SRC_DIR) isn't a directory!"
    exit 1
fi
if ! [[ -d "$DST_DIR" ]]; then
    echo "Destination argument ($DST_DIR) isn't a directory!"
    exit 1
fi

# absolute paths
SRC_DIR="$(realpath "$SRC_DIR")"
DST_DIR="$(realpath "$DST_DIR")"
if [[ "$SRC_DIR" == "$DST_DIR" ]]; then
    echo "Source and destination directory cannot be the same!"
    exit 1
fi
if [[ "$SRC_DIR/" == "$DST_DIR/"* || "$DST_DIR/" == "$SRC_DIR/"* ]]; then
    echo "Source and destination directory cannot be nested!"
    exit
fi

# prompt for conferm
prompt "Are you sure you want to copy missing files from '$SRC_DIR' into '$DST_DIR'"
find "$SRC_DIR" -type f \( -path "$SRC_DIR/Activity/*" -o -path "$SRC_DIR/Monitor/*" -o -path "$SRC_DIR/HRVStatus/*" -o -path "$SRC_DIR/Sleep/*" \) -printf '%P\n' | while IFS= read -r file; do
    SRC_FILE="$SRC_DIR/$file"
    DST_FILE="$DST_DIR/$file"
    if ! [[ -f $DST_FILE ]]; then
        echo -e "\x1b[1;33mCopying missing file: $file\x1b[m"
        mkdir -p "$(dirname "$DST_FILE")"
        cp "$SRC_FILE" "$DST_FILE"
    fi

    cmp -s "$SRC_FILE" "$DST_FILE" || true
    case $? in
    0) ;;
    1) echo -e "\x1b[1;31mFile differ: $file\x1b[m" ;;
    2) echo -e "\x1b[1;31mCompare error: $file\x1b[m" ;;
    esac
done

# prompt for trashing src dir
if exists trash; then
    prompt "Do you want to send to trash the source directory '$SRC_DIR'"
    trash "$SRC_DIR"
    echo "trashed '$SRC_DIR' directory!"
else
    prompt "Do you want to permanently delete the source directory '$SRC_DIR'"
    rm -rf "$SRC_DIR"
    echo "purged '$SRC_DIR' directory!"
fi
