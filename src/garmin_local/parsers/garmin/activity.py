import logging
from datetime import timedelta
from math import ceil

from pydantic import ConfigDict, validate_call

from ...api.wellness.activity import ActivityPayload
from ...errors import EmptyPayloadError
from ...utils.convert import semicircles_to_degrees
from ...utils.ops import insert_with_crash_on_conflict
from . import FitInput, parse_garmin_fit_into_raw_dict

_LOG = logging.getLogger(__name__)


def _clean_split_dicts(split_dict: dict | list[dict], is_session: bool) -> dict | list[dict]:
    if isinstance(split_dict, list):
        return [_clean_split_dicts(i, is_session) for i in split_dict]
    # time
    start_time = split_dict["start_time"]
    end_time = start_time + timedelta(seconds=int(split_dict["total_elapsed_time"]))
    if is_session:
        end_time = start_time + timedelta(seconds=ceil(split_dict["total_elapsed_time"]))
    split_dict["time_range"] = {"start": start_time, "end": end_time}

    # speed
    split_dict["avg_timer_speed"] = split_dict.get("enhanced_avg_speed")
    split_dict["max_speed"] = split_dict.get("enhanced_max_speed")

    # altitude
    split_dict["max_altitude"] = split_dict.get("enhanced_max_altitude")
    split_dict["min_altitude"] = split_dict.get("enhanced_min_altitude")

    # cadence
    avg_cadence = split_dict.get("avg_cadence")
    avg_fractional_cadence = split_dict.get("avg_fractional_cadence")
    if avg_cadence and avg_fractional_cadence:
        avg_cadence = avg_cadence + avg_fractional_cadence
    max_cadence = split_dict.get("max_cadence")
    max_fractional_cadence = split_dict.get("max_fractional_cadence")
    if max_cadence and max_fractional_cadence:
        max_cadence = max_cadence + max_fractional_cadence

    # session stats
    total_training = split_dict.get("total_training_effect")
    if total_training:
        split_dict["total_aerobic_training_effect"] = total_training

    return split_dict


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_activity(fit_input: FitInput, validate: bool = False) -> dict | ActivityPayload:
    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    result = {}

    # sessions and laps stats
    sessions = fit_input.get("session_mesgs")
    laps = fit_input.get("lap_mesgs")
    if sessions:
        result["sessions"] = _clean_split_dicts(sessions, True)
    if laps:
        result["laps"] = _clean_split_dicts(laps, False)

    # parse records
    prev_distance = 0.0
    points = {}
    for msg in fit_input.get("record_mesgs") or []:
        # cadence
        fractional_cadence = msg.get("fractional_cadence")
        cadence = msg.get("cadence")
        if fractional_cadence is not None and cadence is not None:
            msg["cadence"] = cadence + fractional_cadence

        # location
        distance = msg.get("distance")
        if distance is not None:
            msg["distance"] = distance - prev_distance
            prev_distance = distance
        msg["altitude"] = msg.get("enhanced_altitude")
        msg["speed"] = msg.get("enhanced_speed")
        latitude = msg.get("position_lat")
        longitude = msg.get("position_long")
        if latitude is not None and longitude is not None:
            msg["latitude"] = semicircles_to_degrees(latitude)
            msg["longitude"] = semicircles_to_degrees(longitude)

        # insert dictionary into track_points
        insert_with_crash_on_conflict(points, msg["timestamp"], msg)
    result["points"] = points

    # parse event
    stop_time = None
    pauses = []
    for msg in fit_input.get("event_mesgs") or []:
        if msg["event"] == "timer":
            event_type = msg["event_type"]
            if stop_time is None:
                if event_type == "stop_all":
                    stop_time = msg["timestamp"]
            else:
                if event_type == "start":
                    pauses.append({"time_range": {"start": stop_time, "end": msg["timestamp"]}})
                    stop_time = None
    result["pauses"] = pauses

    # parse run/walk/idle splits
    splits = []
    kind_map = {"rwd_walk": "walk", "rwd_run": "run", "rwd_stand": "idle"}
    for msg in fit_input.get("split_mesgs") or []:
        time_range = {"start": msg["start_time"], "end": msg["end_time"]}
        splits.append({"time_range": time_range, "kind": kind_map[msg["split_type"]]})
    result["splits"] = splits

    split_stats = {}
    for msg in fit_input.get("split_summary_mesgs") or []:
        split_stats[kind_map[msg["split_type"]]] = msg["total_timer_time"]
    result["splits_stats"] = split_stats

    # parse time in zones
    for msg in fit_input.get("time_in_zone_mesgs") or []:
        time_in_zone_heart_rate = []
        time_in_zone_power = []

        # heart rate zones
        hr_bounds = msg.get("hr_zone_high_boundary")
        if hr_bounds:
            for bound, time_in_zone in zip(hr_bounds, msg["time_in_hr_zone"]):
                if bound:
                    time_in_zone_heart_rate.append({"upper_bound": bound, "time_in_zone": time_in_zone})

        # power zones
        power_bounds = msg.get("power_zone_high_boundary")
        if power_bounds:
            for bound, time_in_zone in zip(power_bounds, msg["time_in_power_zone"]):
                if bound:
                    time_in_zone_power.append({"upper_bound": bound, "time_in_zone": time_in_zone})

        # publish array
        index = msg["reference_index"]
        match msg["reference_mesg"]:
            case "session":
                result["sessions"][index]["time_in_zone_heart_rate"] = time_in_zone_heart_rate
                result["sessions"][index]["time_in_zone_power"] = time_in_zone_power
            case "lap":
                result["laps"][index]["time_in_zone_heart_rate"] = time_in_zone_heart_rate
                result["laps"][index]["time_in_zone_power"] = time_in_zone_power

    if not result.get("sessions"):
        raise EmptyPayloadError("No sessions specified for garmin activity fit file!")

    # CLEANUPS #

    # make all times fit within activity
    end_sessions = result["sessions"][-1]["time_range"]["end"]
    end_laps = result["laps"][-1]["time_range"]["end"]
    if end_laps > end_sessions and end_laps - end_sessions <= timedelta(seconds=1):
        _LOG.warning("Last session (%s) alligned to last lap (%s)", end_sessions, end_laps)
        result["sessions"][-1]["time_range"]["end"] = end_laps

    # DERIVE MISSING FIELDS #

    # min/max altitude for sessions
    sessions = result["sessions"]
    session_index = 0

    for point in result["points"].values():
        altitude = point.get("altitude")
        timestamp = point["timestamp"]
        # get nth session
        if altitude is None:
            continue
        while session_index < len(sessions) and timestamp > sessions[session_index]["time_range"]["end"]:
            session_index += 1
        if session_index >= len(sessions):
            break
        session = sessions[session_index]
        time_range = session["time_range"]

        # compute min/max altitude for current point
        assert time_range["start"] <= timestamp <= time_range["end"]
        current_min = session.get("min_altitude")
        current_max = session.get("max_altitude")
        if current_min is None or altitude < current_min:
            session["min_altitude"] = altitude
        if current_max is None or altitude > current_max:
            session["max_altitude"] = altitude

    # moving time for sessions and laps
    for session in result["sessions"]:
        session["total_moving_time"] = 0.0
    for lap in result["laps"]:
        lap["total_moving_time"] = 0.0

    session_index = 0
    lap_index = 0
    pause_index = 0
    previous_timestamp = None

    for timestamp, point in result["points"].items():
        if previous_timestamp is None:
            previous_timestamp = timestamp
            continue

        interval_start = previous_timestamp
        interval_end = timestamp

        # Advance to the session and lap containing this interval.
        while session_index < len(result["sessions"]) and interval_start >= result["sessions"][session_index]["time_range"]["end"]:
            session_index += 1
        while lap_index < len(result["laps"]) and interval_start >= result["laps"][lap_index]["time_range"]["end"]:
            lap_index += 1
        if session_index >= len(result["sessions"]) and lap_index >= len(result["laps"]):
            break

        # The current record's speed describes the interval preceding it.
        if point.get("speed") is None or point["speed"] <= 0:
            previous_timestamp = timestamp
            continue
        # Advance pause index independently of session/lap.
        while pause_index < len(result["pauses"]) and result["pauses"][pause_index]["time_range"]["end"] <= interval_start:
            pause_index += 1

        # Compute session moving time independently.
        if session_index < len(result["sessions"]):
            session_range = result["sessions"][session_index]["time_range"]

            session_start = max(interval_start, session_range["start"])
            session_end = min(interval_end, session_range["end"])

            if session_start < session_end:
                moving_duration = session_end - session_start
                check_pause_index = pause_index
                while check_pause_index < len(result["pauses"]) and result["pauses"][check_pause_index]["time_range"]["start"] < session_end:
                    pause_range = result["pauses"][check_pause_index]["time_range"]
                    overlap_start = max(session_start, pause_range["start"])
                    overlap_end = min(session_end, pause_range["end"])
                    if overlap_start < overlap_end:
                        moving_duration -= overlap_end - overlap_start
                    check_pause_index += 1
                result["sessions"][session_index]["total_moving_time"] += max(0.0, moving_duration.total_seconds())

        # Compute lap moving time independently.
        if lap_index < len(result["laps"]):
            lap_range = result["laps"][lap_index]["time_range"]
            lap_start = max(interval_start, lap_range["start"])
            lap_end = min(interval_end, lap_range["end"])
            if lap_start < lap_end:
                moving_duration = lap_end - lap_start
                check_pause_index = pause_index
                while check_pause_index < len(result["pauses"]) and result["pauses"][check_pause_index]["time_range"]["start"] < lap_end:
                    pause_range = result["pauses"][check_pause_index]["time_range"]
                    overlap_start = max(lap_start, pause_range["start"])
                    overlap_end = min(lap_end, pause_range["end"])
                    if overlap_start < overlap_end:
                        moving_duration -= overlap_end - overlap_start
                    check_pause_index += 1
                result["laps"][lap_index]["total_moving_time"] += max(0.0, moving_duration.total_seconds())

        previous_timestamp = timestamp

    # moving speeds
    for session in result["sessions"]:
        distance = session.get("total_distance")
        if distance and session["total_moving_time"] > 0:
            session["avg_moving_speed"] = distance / session["total_moving_time"]

    for lap in result["laps"]:
        distance = lap.get("total_distance")
        if distance and lap["total_moving_time"] > 0:
            lap["avg_moving_speed"] = distance / lap["total_moving_time"]

    if validate:
        return ActivityPayload.model_validate(result)
    return result
