from garmin_fit_sdk import Decoder, Stream

# parsing steps
# file -> stream -> raw_dict -> dict


def parse_fit_file_into_stream(filename):  # file -> stream
    return Stream.from_file(filename)


def parse_fit_stream_into_rawdict(stream):  # stream -> raw_dict
    decoder = Decoder(stream)
    messages, errors = decoder.read()
    if errors:
        raise ValueError(f"Fit parsing errors: {errors}")
    return messages


def parse_fit_rawdict_into_dict(rawdict):  # raw_dict -> dict
    file_id_mesgs = rawdict["file_id_mesgs"]
    assert len(file_id_mesgs) == 1
    match file_id_mesgs[0]["type"]:
        case "activity":
            raise ValueError("TODO activity fit type parsing!")
        case fit_type:
            raise ValueError(f"unsupported fit type: {fit_type}")


def parse_fit_file_into_dict(filename):  # file -> dict
    return parse_fit_stream_into_dict(parse_fit_file_into_stream(filename))


def parse_fit_stream_into_dict(stream):  # stream -> dict
    return parse_fit_rawdict_into_dict(parse_fit_stream_into_rawdict(stream))
