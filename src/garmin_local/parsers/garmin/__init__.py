import io
from enum import Enum, auto
from pathlib import Path

from garmin_fit_sdk import Decoder, Stream

type FitInput = Path | bytes | dict


class FitTypes(Enum):
    ACTIVITY = auto()
    MONITORING = auto()
    SLEEP = auto()
    HRV = auto()
    COURSE = auto()


def bytes_into_garmin_stream(byte_stream: bytes) -> Stream:
    return Stream.from_byte_array(bytearray(byte_stream))


def parse_garmin_fit_into_raw_dict(fit_input: FitInput) -> dict:
    if isinstance(fit_input, dict):
        return fit_input
    if isinstance(fit_input, Path):
        fit_input = Stream.from_file(fit_input)
    if isinstance(fit_input, bytes):
        fit_input = Stream.from_bytes_io(io.BytesIO(fit_input))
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
        case "Course":
            return FitTypes.COURSE
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")
