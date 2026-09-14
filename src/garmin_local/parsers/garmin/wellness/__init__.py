from pydantic import ConfigDict, validate_call

from garmin_local.api.wellness_payload import WellnessPayload, merge_wellness_payloads
from garmin_local.api.wellness_payload.monitoring import merge_monitoring_payloads

from .. import FitInput


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_wellness(fit_input: FitInput | list[FitInput], validate: bool = False) -> dict | WellnessPayload:
    if isinstance(fit_input, list):
        parsed = {}
        for i in fit_input:
            merge_wellness_payloads(parsed, parse_garmin_fit_into_payload_wellness(i))
        if validate:
            return WellnessPayload.model_validate(parsed)
        return parsed

    from .. import parse_garmin_fit_into_raw_dict
    from .hrv import parse_garmin_fit_into_payload_hrv
    from .monitoring import parse_garmin_fit_into_payload_monitoring
    from .sleep import parse_garmin_fit_into_payload_sleep

    fit_input = parse_garmin_fit_into_raw_dict(fit_input)

    wellness_dict = {"activity": [], "monitoring": {}, "sleep": [], "hrv": []}
    file_id_mesgs = fit_input["file_id_mesgs"]
    assert len(file_id_mesgs) == 1
    match file_id_mesgs[0]["type"]:
        case "activity":  # /Activity
            raise ValueError("TODO: acitvity parser")
            # wellness_dict["activity"].append()
        case "monitoring_b":  # /Monitor
            merge_monitoring_payloads(wellness_dict["monitoring"], parse_garmin_fit_into_payload_monitoring(fit_input))
        case 49:  # /Sleep
            wellness_dict["sleep"].append(parse_garmin_fit_into_payload_sleep(fit_input))
        case 68:  # /HRVStatus
            wellness_dict["hrv"].append(parse_garmin_fit_into_payload_hrv(fit_input))
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")
    if validate:
        return WellnessPayload.model_validate(wellness_dict)
    return wellness_dict
