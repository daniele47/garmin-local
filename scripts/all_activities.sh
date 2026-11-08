#!/bin/bash

# Collect all activities from monthly aggregated data

# Configuration variables
# NOTE: can be set in .env file, exported in working shell or a few passed as parameters
# NOTE: env file is sourced, thus it overrides shell env, unless via VAR="${VAR:-fallback}" syntax!
# NOTE: empty variables are treated as missing variables. thus setting variable to be empty is enough to unset it!
#
# - DATA_DIR ($1) ---> url of the directory to copy files into

set -e

# assert required deps are available
for c in jq; do command -v "$c" >/dev/null || {
    echo "missing: $c" >&2
    exit 1
}; done

# get script path and directory
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)"
SCRIPT_ENV="$SCRIPT_DIR/.env"
DATA_DIR="${DST_DIR:-$1}"

# load .env file
if [[ -f "$SCRIPT_ENV" ]]; then source "$SCRIPT_ENV"; fi

# assert all required variables were specified
for v in DATA_DIR; do
    [ -n "${!v}" ] || {
        echo "missing: $v" >&2
        exit 1
    }
done

# show used values
echo "Parameters:" >&2
echo "- (1) DATA_DIR = '$DATA_DIR'" >&2
echo >&2

for file in "$DATA_DIR/parsed_aggregated"/[0-9]*; do
    echo "$file"
done
