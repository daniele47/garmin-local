from pydantic import ConfigDict, validate_call

from ....api.wellness_payload import WellnessPayload
from .. import FitFileTypes, FitInput, parse_garmin_fit_into_type


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_wellness(fit_input: FitInput | list[FitInput], validate: bool = False) -> dict | WellnessPayload:

    if isinstance(fit_input, list):
        from ....api.wellness_payload import merge_wellness_payloads
        from ..wellness import parse_garmin_fit_into_payload_wellness

        parsed = {}
        for i in fit_input:
            merge_wellness_payloads(parsed, parse_garmin_fit_into_payload_wellness(i))
        if validate:
            return WellnessPayload.model_validate(parsed)
        return parsed

    from ....api.wellness_payload.monitoring import merge_monitoring_payloads
    from .. import parse_garmin_fit_into_raw_dict
    from .activity import parse_garmin_fit_into_payload_activity
    from .hrv import parse_garmin_fit_into_payload_hrv
    from .monitoring import parse_garmin_fit_into_payload_monitoring
    from .sleep import parse_garmin_fit_into_payload_sleep

    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    wellness_dict = {"activity": [], "monitoring": {}, "sleep": [], "hrv": []}

    match parse_garmin_fit_into_type(fit_input):
        case FitFileTypes.ACTIVITY:
            wellness_dict["activity"].append(parse_garmin_fit_into_payload_activity(fit_input))
        case FitFileTypes.MONITORING:
            merge_monitoring_payloads(wellness_dict["monitoring"], parse_garmin_fit_into_payload_monitoring(fit_input))
        case FitFileTypes.SLEEP:
            wellness_dict["sleep"].append(parse_garmin_fit_into_payload_sleep(fit_input))
        case FitFileTypes.HRV:
            wellness_dict["hrv"].append(parse_garmin_fit_into_payload_hrv(fit_input))
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")
    if validate:
        return WellnessPayload.model_validate(wellness_dict)
    return wellness_dict
