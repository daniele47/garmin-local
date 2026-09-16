from pydantic import ConfigDict, validate_call

from ...api.wellness import WellnessPayload, merge_wellness_payloads
from ...api.wellness.monitoring import merge_monitoring_payloads
from . import FitInput, FitTypes, parse_garmin_fit_into_raw_dict, parse_garmin_fit_into_type
from .activity import parse_garmin_fit_into_payload_activity
from .hrv import parse_garmin_fit_into_payload_hrv
from .monitoring import parse_garmin_fit_into_payload_monitoring
from .sleep import parse_garmin_fit_into_payload_sleep


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_wellness(fit_input: FitInput | list[FitInput], validate: bool = False) -> dict | WellnessPayload:

    if isinstance(fit_input, list):
        parsed = {}
        for i in fit_input:
            merge_wellness_payloads(parsed, parse_garmin_fit_into_payload_wellness(i))
        if validate:
            return WellnessPayload.model_validate(parsed)
        return parsed

    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    wellness_dict = {"activity": [], "monitoring": {}, "sleep": [], "hrv": []}

    match parse_garmin_fit_into_type(fit_input):
        case FitTypes.ACTIVITY:
            wellness_dict["activity"].append(parse_garmin_fit_into_payload_activity(fit_input))
        case FitTypes.MONITORING:
            merge_monitoring_payloads(wellness_dict["monitoring"], parse_garmin_fit_into_payload_monitoring(fit_input))
        case FitTypes.SLEEP:
            wellness_dict["sleep"].append(parse_garmin_fit_into_payload_sleep(fit_input))
        case FitTypes.HRV:
            wellness_dict["hrv"].append(parse_garmin_fit_into_payload_hrv(fit_input))
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")
    if validate:
        return WellnessPayload.model_validate(wellness_dict)
    return wellness_dict
