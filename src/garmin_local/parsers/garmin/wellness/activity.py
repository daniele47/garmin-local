from pydantic import ConfigDict, validate_call

from ....api.wellness_payload.activity import ActivityPayload
from . import FitInput


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_activity(fit_input: FitInput, validate: bool = False) -> dict | ActivityPayload:
    from .. import parse_garmin_fit_into_raw_dict

    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    result = {}

    # TODO: wip

    if validate:
        return ActivityPayload.model_validate(result)
    return result
