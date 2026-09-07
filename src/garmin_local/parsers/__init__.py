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
        case "activity":        # /Activity
            import garmin_local.parsers.activity as activity
            return activity.parse_activity_raw_dict(raw_dict)
        case "monitoring_b":    # /Monitor
            import garmin_local.parsers.monitoring as monitoring
            return monitoring.parse_monitoring_raw_dict(raw_dict)
        case 49:
            import garmin_local.parsers.sleep as sleep
            return sleep.parse_sleep_raw_dict(raw_dict)
        case 68:
            import garmin_local.parsers.hrv as hrv
            return hrv.parse_hrv_raw_dict(raw_dict)
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")


def parse_fit_file_into_dict(filename):  # file -> dict
    return parse_fit_stream_into_dict(parse_fit_file_into_stream(filename))


def parse_fit_stream_into_dict(stream):  # stream -> dict
    return parse_fit_raw_dict_into_dict(parse_fit_stream_into_raw_dict(stream))


def init_dict_id(raw_dict, fit_type):  # raw_dict -> dict (partial)
    file_id_msg = raw_dict["file_id_mesgs"][0]
    id_dict = {"type": fit_type}
    id_dict["creation_date"] = file_id_msg["time_created"]
    return {"id": id_dict}
