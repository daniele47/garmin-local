from garmin_local.parsers.garmin import FitInput


def parse_garmin_fit_into_payload_wellness(fit_input: FitInput, wellness_dict: dict | None = None) -> dict:  # (3) raw -> (4) payload
    from .. import parse_garmin_fit_into_raw
    from .hrv import parse_garmin_fit_into_payload_hrv
    from .monitoring import parse_garmin_fit_into_payload_monitoring
    from .sleep import parse_garmin_fit_into_payload_sleep

    fit_input = parse_garmin_fit_into_raw(fit_input)

    if wellness_dict is None:
        wellness_dict = {}
    file_id_mesgs = fit_input["file_id_mesgs"]
    assert len(file_id_mesgs) == 1
    match file_id_mesgs[0]["type"]:
        case "activity":  # /Activity
            ...
        case "monitoring_b":  # /Monitor
            wellness_dict = parse_garmin_fit_into_payload_monitoring(fit_input, wellness_dict=wellness_dict)
        case 49:  # /Sleep
            wellness_dict = parse_garmin_fit_into_payload_sleep(fit_input, wellness_dict=wellness_dict)
        case 68:  # /HRVStatus
            wellness_dict = parse_garmin_fit_into_payload_hrv(fit_input, wellness_dict=wellness_dict)
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")
    return wellness_dict
