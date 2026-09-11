from pydantic import validate_call


@validate_call(validate_return=True)
def parse_garmin_fit_raw_into_payload_sleep(raw_dict: dict, wellness_dict: dict | None = None) -> dict:
    result = {}

    # sleep stats
    mesgs = raw_dict["sleep_assessment_mesgs"]
    assert len(mesgs) == 1
    msg = mesgs[0]
    result["stats"] = msg

    # start event
    mesgs = raw_dict["event_mesgs"]
    assert len(mesgs) == 2
    msg = mesgs[0]
    assert msg["event_type"] == "start"
    assert mesgs[1]["event_type"] == "stop"
    start_time = msg["timestamp"]

    # levels
    mesgs = raw_dict["sleep_level_mesgs"]
    levels = []
    for msg in mesgs:
        end_time = msg["timestamp"]
        time_range = {"start": start_time, "end": end_time}
        value = msg["sleep_level"]
        levels.append({"time_range": time_range, "value": value})
        start_time = end_time
    result["levels"] = levels

    if wellness_dict is not None:
        wellness_dict.setdefault("sleep", []).append(result)
    else:
        wellness_dict = result

    return wellness_dict
