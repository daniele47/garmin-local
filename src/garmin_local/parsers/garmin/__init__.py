from enum import Enum, auto
from pathlib import Path
from typing import TypeAlias

from garmin_fit_sdk import Decoder, Stream

FitInput: TypeAlias = str | Path | Stream | dict


class FitTypes(Enum):
    ACTIVITY = auto()
    MONITORING = auto()
    SLEEP = auto()
    HRV = auto()
    COURSE = auto()
    LOCATION = auto()


def parse_garmin_fit_into_raw_dict(fit_input: FitInput) -> dict:
    if isinstance(fit_input, dict):
        return fit_input
    if isinstance(fit_input, Path):
        fit_input = str(fit_input)
    if isinstance(fit_input, str):
        fit_input = Stream.from_file(fit_input)
    decoder = Decoder(fit_input)
    messages, errors = decoder.read()
    if errors:
        raise ValueError(f"Fit parsing errors: {errors}")
    return messages


def parse_garmin_fit_into_type(fit_input: FitInput) -> FitTypes:
    fit_input = parse_garmin_fit_into_raw_dict(fit_input)

    file_id_mesgs = fit_input["file_id_mesgs"]
    assert len(file_id_mesgs) == 1
    match file_id_mesgs[0]["type"]:
        case "activity":  # /Activity
            return FitTypes.ACTIVITY
        case "monitoring_b":  # /Monitor
            return FitTypes.MONITORING
        case 49:  # /Sleep
            return FitTypes.SLEEP
        case 68:  # /HRVStatus
            return FitTypes.HRV
        case "course":  # /Courses
            return FitTypes.COURSE
        case 8:  # /Location
            return FitTypes.LOCATION
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")
