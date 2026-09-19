import sys
from pathlib import Path

from garmin_fit_sdk import Stream

from garmin_local.api.wellness import WellnessPayload, merge_wellness_payloads
from garmin_local.errors import EmptyPayloadError
from garmin_local.parsers.garmin import bytes_into_garmin_stream
from garmin_local.parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness

from ..parsers.garmin.activity import parse_garmin_fit_into_payload_activity
from ..parsers.garmin.hrv import parse_garmin_fit_into_payload_hrv
from ..parsers.garmin.monitoring import parse_garmin_fit_into_payload_monitoring
from ..parsers.garmin.sleep import parse_garmin_fit_into_payload_sleep
from ..parsers.gpx import parse_gpx_into_gpx_payload


def parse_file(args):
    _parse_file(args.type, args.filename, args.file_output)


def parse_wellness(args):
    fm = args.file_merge or args.file_inplace
    fo = args.file_output or args.file_inplace
    _parse_wellness(args.filenames, fm, fo)


def _parse_file(filetype: str, filename: str, into_file: str | None = None):
    if filename == "-":
        sys.stderr.write(f"Parsing stdin as {filetype}...\n")
        sys.stderr.flush()
        content = sys.stdin.buffer.read()
    else:
        sys.stderr.write(f"Parsing file {filename} as {filetype}...\n")
        sys.stderr.flush()
        content = Path(filename).read_bytes()

    parsed_dict = None
    match filetype:
        case "activity":
            content = Stream.from_byte_array(bytearray(content))
            parsed_dict = parse_garmin_fit_into_payload_activity(content, validate=True)
        case "hrv":
            content = Stream.from_byte_array(bytearray(content))
            parsed_dict = parse_garmin_fit_into_payload_hrv(content, validate=True)
        case "monitoring":
            content = Stream.from_byte_array(bytearray(content))
            parsed_dict = parse_garmin_fit_into_payload_monitoring(content, validate=True)
        case "sleep":
            content = Stream.from_byte_array(bytearray(content))
            parsed_dict = parse_garmin_fit_into_payload_sleep(content, validate=True)
        case "wellness":
            content = Stream.from_byte_array(bytearray(content))
            parsed_dict = parse_garmin_fit_into_payload_wellness(content, validate=True)
        case "course":
            content = Stream.from_byte_array(bytearray(content))
            raise ValueError("todo: course parser")
            # validate_api = parse_garmin_fit_into_payload_course(content)
        case "gpx":
            content = content.decode("utf-8")
            parsed_dict = parse_gpx_into_gpx_payload(content, validate=True)
    if into_file is None:
        json = parsed_dict.model_dump_json(indent=2)
        print(json)
    else:
        sys.stderr.write(f"Writing to output file ({into_file}) ...\n")
        json = parsed_dict.model_dump_json()
        Path(into_file).write_text(json)


def _parse_wellness(filenames: list[str], merge_file: str | None = None, into_file: str | None = None):
    use_stdin = "-" in filenames
    filenames = [x for x in filenames if x != "-"]
    wellness = {}
    if merge_file is not None and Path(merge_file).exists():
        sys.stderr.write(f"Parsing merge file ({merge_file}) ...\n")
        model_json = WellnessPayload.model_validate_json(Path(merge_file).read_text())
        merge_wellness_payloads(wellness, model_json.model_dump())
    if use_stdin:
        sys.stderr.write("Parsing stdin...\n")
        stdin_content = bytes_into_garmin_stream(sys.stdin.buffer.read())
        merge_wellness_payloads(wellness, parse_garmin_fit_into_payload_wellness(stdin_content))
    files = len(filenames)
    sys.stderr.write("Parsing files...\n")
    for i, f in enumerate(filenames):
        msg = f"({i}/{files}) Parsing file {f}: "
        try:
            f = Path(f)
            merge_wellness_payloads(wellness, parse_garmin_fit_into_payload_wellness(f))
            sys.stderr.write(f"\033[K{msg} OK!\r")
        except EmptyPayloadError as e:
            sys.stderr.write(f"\033[K{msg}: {e}!\n")
    sys.stderr.write("\033[K")
    sys.stderr.flush()
    if into_file is None:
        json = WellnessPayload.model_validate(wellness).model_dump_json(indent=2)
        print(json)
    else:
        sys.stderr.write(f"Writing to output file ({into_file}) ...\n")
        json = WellnessPayload.model_validate(wellness).model_dump_json()
        Path(into_file).write_text(json)
