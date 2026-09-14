from pydantic import ConfigDict, validate_call

from garmin_local.api.wellness_payload.sleep import SleepPayload

from . import FitInput


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_sleep(fit_input: FitInput, validate: bool = False) -> dict | SleepPayload:
    from .. import parse_garmin_fit_into_raw_dict

    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    result = {}

    # sleep stats
    mesgs = fit_input["sleep_assessment_mesgs"]
    assert len(mesgs) == 1
    msg = mesgs[0]
    result["stats"] = msg

    # start event
    mesgs = fit_input["event_mesgs"]
    assert len(mesgs) == 2
    msg = mesgs[0]
    assert msg["event_type"] == "start"
    assert mesgs[1]["event_type"] == "stop"
    start_time = msg["timestamp"]

    # levels
    mesgs = fit_input["sleep_level_mesgs"]
    levels = []
    for msg in mesgs:
        end_time = msg["timestamp"]
        time_range = {"start": start_time, "end": end_time}
        value = msg["sleep_level"]
        levels.append({"time_range": time_range, "value": value})
        start_time = end_time
    result["levels"] = levels

    if validate:
        SleepPayload.model_validate(result)
    return result
