from garmin_local.parsers.garmin import FitInput


def parse_garmin_fit_into_payload_hrv(fit_input: FitInput, wellness_dict: dict | None = None) -> dict:
    from .. import parse_garmin_fit_into_raw

    fit_input = parse_garmin_fit_into_raw(fit_input)
    result = {}

    # status stats
    mesgs = fit_input["hrv_status_summary_mesgs"]
    assert len(mesgs) == 1
    msg = mesgs[0]
    result["status"] = msg["status"]

    # hrv values
    mesgs = fit_input["hrv_value_mesgs"]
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
