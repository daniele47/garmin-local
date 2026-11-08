#!/bin/bash

# This script fills in the gap of `gl backup-update` command being unable to copy from any url other then local filesystem.
# For example mtp wouldn't work normally. But this relies on `kioclient` which is a kde tool, thus it doesn't universally work on linux!
# BUT THAT DOESN'T MATTER. I AM A KDE SUPREMACIST ;-)

# Configuration variables
# - MTP_DIR ($1) ---> url of the mtp directory to read from (in reality it can be ANY url `kioclient` understands!)
# - DATA_DIR ($2) ---> url of the directory to copy files into
# - PARSE_DATA ($3) ---> set to true to automatically parse files once they are copied into place

set -e

# get script path and directory
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)"
SCRIPT_ENV="$SCRIPT_DIR/.env"
SCRIPT_UTILS="$SCRIPT_DIR/.utils"

# parameters
MTP_DIR="${MTP_DIR:-$1}"
DATA_DIR="${DST_DIR:-$2}"
PARSE_DATA="${PARSE_DATA:-$3}"

# source scripts
source "$SCRIPT_UTILS"
if [[ -f "$SCRIPT_ENV" ]]; then source "$SCRIPT_ENV"; fi

# run checks
assert_deps kioclient jq
assert_vars_exist MTP_DIR DATA_DIR PARSE_DATA

# show used values
log "Parameters:"
log "- (1) MTP_DIR = '$MTP_DIR'"
log "- (2) DATA_DIR = '$DATA_DIR'"
log "- (3) PARSE_DATA = '$PARSE_DATA'"

# needed values
DATA_DIRS=("Activity" "Sleep" "HRVStatus" "Monitor")
COUNT_MISSING=0
COUNT_TOTAL=0

for dir in "${DATA_DIRS[@]}"; do
    echo "Working on directory '$dir'..."
    mtpdir="$MTP_DIR/$dir"
    dstdir="$DATA_DIR/$dir"
    mkdir -p "$dstdir"

    # work on individual files
    FILES=()
    while IFS= read -r file; do
        # skip not files
        case "$file" in
        "" | .) continue ;;
        esac
        mtpfile="$mtpdir/$file"
        dstfile="$dstdir/$file"
        ((COUNT_TOTAL += 1))
        if [[ -f "$dstfile" ]]; then continue; fi
        ((COUNT_MISSING += 1))
        FILES+=("$mtpfile")
    done < <(kioclient ls "$mtpdir")

    # copy missing files in batches (1 batch x dir)
    if [[ "${#FILES[@]}" -gt 0 ]]; then
        echo "Copying ${#FILES[@]} missing files from directory '$dir'"
        kioclient cp "${FILES[@]}" "$dstdir"
    else
        echo "Nothing to copy from directory '$dir'!"
    fi
    echo "--------------------------------------------------------------------------------"
    echo
done

# cleanup progress and print final stats
echo "Copied $COUNT_MISSING out of $COUNT_TOTAL files found!"

# run parser if requested
if [[ "$PARSE_DATA" == "true" ]]; then
    cd "$SCRIPT_DIR"
    uv run gl bp "$DATA_DIR"
fi
