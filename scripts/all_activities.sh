#!/bin/bash

# Collect all activities from monthly aggregated data

# Configuration variables
# NOTE: can be set in .env file, exported in working shell or a few passed as parameters
# NOTE: env file is sourced, thus it overrides shell env, unless via VAR="${VAR:-fallback}" syntax!
# NOTE: empty variables are treated as missing variables. thus setting variable to be empty is enough to unset it!
#
# - DATA_DIR ($1) ---> url of the directory to copy files into

set -e

# get script path and directory
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)"
SCRIPT_ENV="$SCRIPT_DIR/.env"
SCRIPT_UTILS="$SCRIPT_DIR/.utils"

# parameters
DATA_DIR="${DST_DIR:-$1}"

# source scripts
source "$SCRIPT_UTILS"
if [[ -f "$SCRIPT_ENV" ]]; then source "$SCRIPT_ENV"; fi

# run checks
assert_deps jq
assert_vars_exist DATA_DIR

# show used values
log "Parameters:"
log "- (1) DATA_DIR = '$DATA_DIR'"

for file in "$DATA_DIR/parsed_aggregated"/[0-9]*; do
    echo "$file"
done
