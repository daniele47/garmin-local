#!/bin/bash

# This script fills in the gap of `gl backup-update` command being unable to copy from any url other then local filesystem.
# For example mtp wouldn't work normally. But this relies on `kioclient` which is a kde tool, thus it doesn't universally work on linux!
# BUT THAT DOESN'T MATTER. I AM A KDE SUPREMACIST ;-)

# Configuration variables
# NOTE: can be set in .env file, exported in working shell or a few passed as parameters
# NOTE: env file is sourced, thus it overrides shell env, unless via VAR="${VAR:-fallback}" syntax!
# NOTE: empty variables are treated as missing variables. thus setting variable to be empty is enough to unset it!
#
# - MTP_DIR ($1) ---> url of the mtp directory to read from (in reality it can be ANY url `kioclient` understands!)
# - DATA_DIR ($2) ---> url of the directory to copy files into
# - PARSE_DATA   ---> set to anything to automatically parse files once they are copied into place

set -e

# assert required deps are available
for c in kioclient jq; do command -v "$c" >/dev/null || {
    echo "missing: $c" >&2
    exit 1
}; done

# get script path and directory
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)"
SCRIPT_ENV="$SCRIPT_DIR/.env"
MTP_DIR="${MTP_DIR:-$1}"
DATA_DIR="${DATA_DIR:-$2}"

# load .env file
if [[ -f "$SCRIPT_ENV" ]]; then source "$SCRIPT_ENV"; fi

# assert all required variables were specified
for v in MTP_DIR DATA_DIR; do
    [ -n "${!v}" ] || {
        echo "missing: $v" >&2
        exit 1
    }
done

# show used values
echo "Parameters:"
echo "- (1) MTP_DIR = '$MTP_DIR'"
echo "- (2) DATA_DIR = '$DATA_DIR'"
echo "-     PARSE_DATA = '$PARSE_DATA'"
echo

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
if [[ -n "$PARSE_DATA" ]]; then
    cd "$SCRIPT_DIR"
    uv run gl bp "$DATA_DIR"
fi
