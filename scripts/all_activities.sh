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
CONVERT_CSV="${CONVERT_CSV:-$2}"
assert_vars_exist_log DATA_DIR CONVERT_CSV

# actual script
sessions='[]'
for file in "${DATA_DIR}/parsed_aggregated"/[0-9]*; do
    log "Parsing file: $file..."
    result=$(uv run gl pw "$file" 2>/dev/null | jq '[.activity[].sessions[]]')
    sessions=$(jq -n --slurpfile a <(echo "$sessions") --slurpfile b <(echo "$result") '$a[0] + $b[0]')
done

# sort and dedup
sessions=$(jq 'unique_by(.time_range.start)' <<<"$sessions")

if [[ "$CONVERT_CSV" == "true" ]]; then
    echo "$sessions" |
        jq 'sort_by(.total_distance) | [.[] | {
            start: (.time_range.start | fromdateiso8601 | strftime("%Y-%m-%dT%H:%M:%S")), end: (.time_range.end | fromdateiso8601 | strftime("%Y-%m-%dT%H:%M:%S")) ,
            sport, city: .extras.city, total_time, total_timer_time, total_moving_time} + {distance: ((.total_distance / 1000 * 1000 | round) / 1000), } + {
            avg_speed, avg_timer_speed, avg_moving_speed, max_speed, avg_heart_rate, max_heart_rate, min_altitude, max_altitude, total_ascent, total_descent, total_calories, total_cycles}]' |
        jq -r '(.[0] | keys_unsorted) as $keys | $keys, (.[] | [.[$keys[]]]) | @csv'
else
    echo "$sessions"
fi
