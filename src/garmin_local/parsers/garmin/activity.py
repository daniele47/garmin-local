import logging
from datetime import timedelta

from pydantic import ConfigDict, validate_call

from ...api.wellness.activity import ActivityPayload
from ...errors import EmptyPayloadError
from ...utils.convert import semicircles_to_degrees
from ...utils.ops import insert_with_crash_on_conflict
from . import FitInput, parse_garmin_fit_into_raw_dict

_LOG = logging.getLogger(__name__)


def _clean_split_dicts(split_dict: dict | list[dict]) -> dict | list[dict]:
    if isinstance(split_dict, list):
        return [_clean_split_dicts(i) for i in split_dict]
    # time
    start_time = split_dict["start_time"]
    end_time = start_time + timedelta(seconds=int(split_dict["total_elapsed_time"]))
    split_dict["time_range"] = {"start": start_time, "end": end_time}
    split_dict["total_timer_time"] = int(split_dict["total_timer_time"])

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
        result["sessions"] = _clean_split_dicts(sessions)
    if laps:
        result["laps"] = _clean_split_dicts(laps)

    # parse records
    prev_distance = 0.0
    points = {}
    end_points = None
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
        end_points = msg["timestamp"]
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

    # clear splits over last session bounds
    end_sessions = result["sessions"][-1]["time_range"]["end"]
    i = 0
    for split in result["splits"]:
        i += 1
        if split["time_range"]["end"] > end_sessions:
            if split["time_range"]["start"] >= end_sessions:
                i -= 1
            else:
                split["time_range"]["end"] = end_sessions
            break
    result["splits"] = result["splits"][:i]

    # make all times fit within activity
    max_alignment = timedelta()
    aligned_to = ""
    if len(result["laps"]) > 0:
        end_laps = result["laps"][-1]["time_range"]["end"]
        if end_laps > end_sessions:
            max_alignment = end_laps - end_sessions
            aligned_to = "laps"
    if end_points is not None and end_points > end_sessions:
        alignment = end_points - end_sessions
        if alignment > max_alignment:
            max_alignment = alignment
            aligned_to = "point"
    if max_alignment > timedelta() and max_alignment <= timedelta(seconds=3):
        _LOG.warning("Last session (%s) alligned to last %s (%s)", end_sessions, aligned_to, end_sessions + max_alignment)
        result["sessions"][-1]["time_range"]["end"] += max_alignment

    if validate:
        return ActivityPayload.model_validate(result)
    return result
