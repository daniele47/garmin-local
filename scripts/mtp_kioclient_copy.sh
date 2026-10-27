#!/bin/bash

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
DST_DIR="${DST_DIR:-$2}"

# load .env file
if [[ -f "$SCRIPT_ENV" ]]; then source "$SCRIPT_ENV"; fi

# assert all required variables were specified
for v in MTP_DIR DST_DIR; do
    [ -n "${!v}" ] || {
        echo "missing: $v" >&2
        exit 1
    }
done

# show used values
echo "Parameters:"
echo "- (1) MTP_DIR = '$MTP_DIR'"
echo "- (2) DST_DIR = '$DST_DIR'"
echo

# needed values
DATA_DIRS=("Activity" "Sleep" "HRVStatus" "Monitor")
COUNT_MISSING=0
COUNT_TOTAL=0

for dir in "${DATA_DIRS[@]}"; do
    echo -ne "\r\033[K" >&2
    echo "Working on directory '$dir'..."
    mtpdir="$MTP_DIR/$dir"
    dstdir="$DST_DIR/$dir"
    mkdir -p "$dstdir"

    # work on individual files
    while IFS= read -r file; do
        # skip not files
        case "$file" in
        "" | .) continue ;;
        esac
        id="$dir/$file"
        mtpfile="$mtpdir/$file"
        dstfile="$dstdir/$file"
        echo -ne "\r\033[KCoping file '$id' ($COUNT_MISSING/$COUNT_TOTAL)..." >&2
        ((COUNT_TOTAL += 1))
        if [[ -f "$dstfile" ]]; then continue; fi
        ((COUNT_MISSING += 1))

        # copy missing files
        kioclient cp "$mtpfile" "$dstfile"
    done < <(kioclient ls "$mtpdir")
done

# cleanup progress and print final stats
echo -ne "\r\033[K" >&2
echo "Copied $COUNT_MISSING out of $COUNT_TOTAL files found!"
