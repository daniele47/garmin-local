from pydantic import ConfigDict, validate_call

from ....api.wellness_payload.hrv import HrvPayload
from . import FitInput


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_hrv(fit_input: FitInput, validate: bool = False) -> dict | HrvPayload:
    from .. import parse_garmin_fit_into_raw_dict

    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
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
        value = msg.get("value")
        if value is not None:
            values[time] = value
    result["values"] = values

    if validate:
        return HrvPayload.model_validate(result)
    return result
