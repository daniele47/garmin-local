from pydantic import validate_call


@validate_call(validate_return=True)
def parse_garmin_fit_raw_into_payload_hrv(raw_dict: dict, wellness_dict: dict | None = None) -> dict:
    result = {}

    # status stats
    mesgs = raw_dict["hrv_status_summary_mesgs"]
    assert len(mesgs) == 1
    msg = mesgs[0]
    result["status"] = msg["status"]

    # hrv values
    mesgs = raw_dict["hrv_value_mesgs"]
    values = {}
    for msg in mesgs:
        time = msg["timestamp"]
        assert time not in values
        values[time] = msg["value"]
    result["values"] = values

    if wellness_dict is not None:
        wellness_dict.setdefault("hrv", []).append(result)
    else:
        wellness_dict = result

    return wellness_dict
