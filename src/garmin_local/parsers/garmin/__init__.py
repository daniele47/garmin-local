from garmin_fit_sdk import Decoder, Stream
from pydantic import ConfigDict, validate_call

# 3 pass parsing:
# (1) fit file -> (2) fit stream -> (3) fit raw dict -> (4) payload dict
# NOTE: manually validate into Payload APIs


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_file_into_stream(fit_file: str) -> Stream:  # (1) file -> (2) stream
    return Stream.from_file(fit_file)


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_stream_into_raw(fit_stream: Stream) -> dict:  # (2) stream -> (3) raw
    decoder = Decoder(fit_stream)
    messages, errors = decoder.read()
    if errors:
        raise ValueError(f"Fit parsing errors: {errors}")
    return messages


@validate_call(validate_return=True)
def parse_garmin_fit_raw_into_payload(raw_dict: dict, wellness_dict: dict | None = None) -> dict:  # (3) raw -> (4) payload
    from .hrv import parse_garmin_fit_raw_into_payload_hrv
    from .monitoring import parse_garmin_fit_raw_into_payload_monitoring
    from .sleep import parse_garmin_fit_raw_into_payload_sleep

    if wellness_dict is None:
        wellness_dict = {}
    file_id_mesgs = raw_dict["file_id_mesgs"]
    assert len(file_id_mesgs) == 1
    match file_id_mesgs[0]["type"]:
        case "activity":  # /Activity
            ...
        case "monitoring_b":  # /Monitor
            wellness_dict = parse_garmin_fit_raw_into_payload_monitoring(raw_dict, wellness_dict=wellness_dict)
        case 49:  # /Sleep
            wellness_dict = parse_garmin_fit_raw_into_payload_sleep(raw_dict, wellness_dict=wellness_dict)
        case 68:  # /HRVStatus
            wellness_dict = parse_garmin_fit_raw_into_payload_hrv(raw_dict, wellness_dict=wellness_dict)
        case "course":  # /Courses
            ...
        case 8:  # /Location
            ...
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")
    return wellness_dict


# SHORTCUTS #
@validate_call()
def parse_garmin_fit_file_into_raw(fit_file: str) -> dict:  # (1) file -> (3) raw
    return parse_garmin_fit_stream_into_raw(parse_garmin_fit_file_into_stream(fit_file))


@validate_call()
def parse_garmin_fit_file_into_payload(fit_file: str, wellness_dict: dict | None = None) -> dict:  # (1) file -> (4) payload
    return parse_garmin_fit_raw_into_payload(parse_garmin_fit_file_into_raw(fit_file), wellness_dict=wellness_dict)


@validate_call(config=ConfigDict(arbitrary_types_allowed=True))
def parse_garmin_fit_stream_into_payload(fit_stream: Stream, wellness_dict: dict | None = None) -> dict:  # (2) stream -> (4) payload
    return parse_garmin_fit_raw_into_payload(parse_garmin_fit_stream_into_raw(fit_stream), wellness_dict=wellness_dict)
