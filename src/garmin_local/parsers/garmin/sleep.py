from pydantic import ConfigDict, validate_call

from garmin_local.errors import EmptyPayloadError

from ...api.wellness.sleep import SleepPayload
from . import FitInput, parse_garmin_fit_into_raw_dict


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_sleep(fit_input: FitInput, validate: bool = False) -> dict | SleepPayload:
    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    result = {}

    # sleep stats
    mesgs = fit_input.get("sleep_assessment_mesgs")
    if mesgs:
        assert len(mesgs) == 1
        msg = mesgs[0]
        result["stats"] = msg

    # start event
    mesgs = fit_input.get("event_mesgs")
    if mesgs:
        assert len(mesgs) == 2
        msg = mesgs[0]
        assert msg["event_type"] == "start"
        assert mesgs[1]["event_type"] == "stop"
        start_time = msg["timestamp"]

        # levels
        mesgs = fit_input["sleep_level_mesgs"] or []
        levels = []
        for msg in mesgs:
            end_time = msg["timestamp"]
            time_range = {"start": start_time, "end": end_time}
            value = msg["sleep_level"]
            levels.append({"time_range": time_range, "value": value})
            start_time = end_time
        result["levels"] = levels

    # empty sleep payload
    if not result.get("levels"):
        raise EmptyPayloadError("No levels specified for garmin sleep fit file!")

    if validate:
        return SleepPayload.model_validate(result)
    return result
