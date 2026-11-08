#!/bin/bash

# Collect all activities from monthly aggregated data

# Configuration variables
# - DATA_DIR ($1) ---> url of the directory to copy files into

set -e

# get script path and directory
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)"
SCRIPT_ENV="$SCRIPT_DIR/.env"
SCRIPT_UTILS="$SCRIPT_DIR/.utils"

# source scripts
source "$SCRIPT_UTILS"
if [[ -f "$SCRIPT_ENV" ]]; then source "$SCRIPT_ENV"; fi

# run checks
assert_deps jq

# setting parameters
DATA_DIR="${DATA_DIR:-$1}"
assert_vars_exist_log DATA_DIR

# actual script
for file in "${DATA_DIR}/parsed_aggregated"/[0-9]*; do
    uv run gl pw "$file"
done
