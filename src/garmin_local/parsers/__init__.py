from garmin_fit_sdk import Decoder, Stream

# parsing steps
# file -> stream -> raw_dict -> dict


def parse_fit_file_into_stream(filename):  # file -> stream
    return Stream.from_file(filename)


def parse_fit_stream_into_raw_dict(stream):  # stream -> raw_dict
    decoder = Decoder(stream)
    messages, errors = decoder.read()
    if errors:
        raise ValueError(f"Fit parsing errors: {errors}")
    return messages


def parse_fit_raw_dict_into_dict(raw_dict):  # raw_dict -> dict
    file_id_mesgs = raw_dict["file_id_mesgs"]
    assert len(file_id_mesgs) == 1
    match file_id_mesgs[0]["type"]:
        case "activity":
            import garmin_local.parsers.activity as activity
            return activity.parse_activity_raw_dict(raw_dict)
        case "monitoring_b":
            import garmin_local.parsers.monitoring as monitoring
            return monitoring.parse_monitoring_raw_dict(raw_dict)
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")


def parse_fit_file_into_dict(filename):  # file -> dict
    return parse_fit_stream_into_dict(parse_fit_file_into_stream(filename))


def parse_fit_stream_into_dict(stream):  # stream -> dict
    return parse_fit_raw_dict_into_dict(parse_fit_stream_into_raw_dict(stream))
