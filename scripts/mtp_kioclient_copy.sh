#!/bin/bash

set -e

# assert required deps are available
for c in kioclient jq; do command -v "$c" >/dev/null || {
    echo "missing: $c" >&2
    exit 1
}; done

# get script path and directory
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)"
SCRIPT_PATH="${SCRIPT_DIR}/$(basename -- "${BASH_SOURCE[0]}")"
SCRIPT_ENV="$SCRIPT_DIR/.env"
MTP_DIR="${MTP_DIR:-$1}"
DST_DIR="${DST_DIR:-$2}"

# load .env file
if [[ -f "$SCRIPT_ENV" ]]; then source "$SCRIPT_ENV"; fi

# assert all required variables were specified
for v in MTP_DIR DATA_DIRS; do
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
DATA_DIRS=("Activity", "Sleep", "HRVStatus", "Monitor")
PARSED_FILES_DIR="$DST_DIR/parsed_files"

kioclient ls "$MTP_DIR"
