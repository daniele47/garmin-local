from pydantic import ConfigDict, validate_call

from garmin_local.errors import EmptyPayloadError

from ...api.wellness.hrv import HrvPayload
from . import FitInput, parse_garmin_fit_into_raw_dict


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_hrv(fit_input: FitInput, validate: bool = False) -> dict | HrvPayload:

    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    result = {}

    # status stats
    mesgs = fit_input.get("hrv_status_summary_mesgs")
    if mesgs:
        assert len(mesgs) == 1
        msg = mesgs[0]
        result["status"] = msg["status"]

    # hrv values
    mesgs = fit_input.get("hrv_value_mesgs")
    if mesgs:
        values = {}
        for msg in mesgs:
            time = msg["timestamp"]
            assert time not in values
            value = msg.get("value")
            if value is not None:
                values[time] = value
        result["values"] = values

    if not result.get("values"):
        raise EmptyPayloadError("No values specified for garmin hrv fit file!")

    if validate:
        return HrvPayload.model_validate(result)
    return result
