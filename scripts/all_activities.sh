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
        jq -r '
    def duration:
    if . == null then null
    else
        "\(floor / 3600 | floor | tostring | if length < 2 then "0"+. else . end):\((floor % 3600 / 60) | floor | tostring | if length < 2 then "0"+. else . end):\((floor % 60) | tostring | if length < 2 then "0"+. else . end)"
    end;
    sort_by(.time_range.start) |
        [.[] | {
            start: .time_range.start,
            end: .time_range.end,
            sport,
            city: .extras.city,
            total_time: (.total_time | duration),
            total_timer_time: (.total_timer_time | duration),
            total_moving_time: (.total_moving_time | duration),
            distance: ((.total_distance / 1000 | . * 1000 | round) / 1000),
            avg_speed: ((.avg_speed * 360 | round) / 100),
            avg_timer_speed: ((.avg_timer_speed * 360 | round) / 100),
            avg_moving_speed: ((.avg_moving_speed * 360 | round) / 100),
            max_speed: ((.max_speed * 360 | round) / 100),
            avg_heart_rate: (.avg_heart_rate | if . == null then null else round end),
            max_heart_rate: (.max_heart_rate | if . == null then null else round end),
            min_altitude: (.min_altitude | if . == null then null else round end),
            max_altitude: (.max_altitude | if . == null then null else round end),
            total_ascent: (.total_ascent | if . == null then null else round end),
            total_descent: (.total_descent | if . == null then null else round end),
            total_calories: (.total_calories | if . == null then null else round end),
            total_cycles: (.total_cycles | if . == null then null else round end),
        }] |
            (.[0] | keys_unsorted) as $keys |
            $keys, (.[] | [.[$keys[]]]) |
            @csv
        '
else
    echo "$sessions"
fi
