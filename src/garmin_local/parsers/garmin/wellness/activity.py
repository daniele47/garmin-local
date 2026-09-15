from datetime import timedelta

from pydantic import ConfigDict, validate_call

from ....api.wellness_payload.activity import ActivityPayload
from . import FitInput


def clean_split_dicts(split_dict: dict | list[dict]) -> dict | list[dict]:
    if isinstance(split_dict, list):
        return [clean_split_dicts(i) for i in split_dict]
    # time
    start_time = split_dict["start_time"]
    end_time = start_time + timedelta(seconds=int(split_dict["total_elapsed_time"]))
    split_dict["time_range"] = {"start": start_time, "end": end_time}

    # speed
    split_dict["avg_speed"] = split_dict.get("enhanced_avg_speed")
    split_dict["max_speed"] = split_dict.get("enhanced_max_speed")

    # elevation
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
    from .. import parse_garmin_fit_into_raw_dict

    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    result = {}

    # sessions and laps stats
    result["sessions_stats"] = clean_split_dicts(fit_input["session_mesgs"])
    result["laps_stats"] = clean_split_dicts(fit_input["lap_mesgs"])

    if validate:
        return ActivityPayload.model_validate(result)
    return result
