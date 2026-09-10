from garmin_fit_sdk import Stream, Decoder

# 3 pass parsing:
# (1) fit file -> (2) fit stream -> (3) fit raw dict -> (4) payload dict
# NOTE: manually validate into Payload APIs


def parse_garmin_fit_file_into_stream(fit_file):  # (1) file -> (2) stream
    return Stream.from_file(fit_file)


def parse_garmin_fit_stream_into_raw(fit_stream):  # (2) stream -> (3) raw
    decoder = Decoder(fit_stream)
    messages, errors = decoder.read()
    if errors:
        raise ValueError(f"Fit parsing errors: {errors}")
    return messages


def parse_garmin_fit_raw_into_payload(raw_dict, wellness_dict=None):  # (3) raw -> (4) payload
    if wellness_dict is None:
        wellness_dict = {}
    assert isinstance(wellness_dict, dict)
    file_id_mesgs = raw_dict["file_id_mesgs"]
    assert len(file_id_mesgs) == 1
    match file_id_mesgs[0]["type"]:
        case "activity":        # /Activity
            ...
        case "monitoring_b":    # /Monitor
            ...
        case 49:                # /Sleep
            ...
        case 68:                # /HRVStatus
            ...
        case "course":          # /Courses
            ...
        case 8:                 # /Location
            ...
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")
    return wellness_dict


# SHORTCUTS #
def parse_garmin_fit_file_into_raw(fit_file):  # (1) file -> (3) raw
    return parse_garmin_fit_stream_into_raw(parse_garmin_fit_file_into_stream(fit_file))


def parse_garmin_fit_file_into_payload(fit_file, wellness_dict=None):  # (1) file -> (4) payload
    return parse_garmin_fit_raw_into_payload(parse_garmin_fit_file_into_raw(fit_file), wellness_dict=wellness_dict)


def parse_garmin_fit_stream_into_payload(fit_stream, wellness_dict=None):  # (2) stream -> (4) payload
    return parse_garmin_fit_raw_into_payload(parse_garmin_fit_stream_into_raw(fit_stream), wellness_dict=wellness_dict)
