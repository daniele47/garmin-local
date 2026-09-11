from pydantic import validate_call


@validate_call(validate_return=True)
def parse_garmin_fit_raw_into_payload_monitoring(raw_dict: dict, wellness_dict: dict | None = None) -> dict:
    type_name = "monitoring"
    if wellness_dict is None:
        wellness_dict = {}
    if type_name not in wellness_dict:
        wellness_dict[type_name] = {}

    raise ValueError("TODO: MONITORING PARSING!")

    return wellness_dict
