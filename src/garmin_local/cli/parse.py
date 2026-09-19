import logging
import sys
from pathlib import Path

from garmin_fit_sdk import Stream

from ..api.wellness import WellnessPayload, merge_wellness_payloads
from ..errors import EmptyPayloadError
from ..parsers.garmin import FitTypes, bytes_into_garmin_stream, parse_garmin_fit_into_type
from ..parsers.garmin.activity import parse_garmin_fit_into_payload_activity
from ..parsers.garmin.hrv import parse_garmin_fit_into_payload_hrv
from ..parsers.garmin.monitoring import parse_garmin_fit_into_payload_monitoring
from ..parsers.garmin.sleep import parse_garmin_fit_into_payload_sleep
from ..parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness
from ..parsers.gpx import parse_gpx_into_gpx_payload

_LOG = logging.getLogger(__name__)


def parse_file(args):
    filename = args.filename
    filetype = args.type
    if filetype is None:
        match Path(filename).suffix.lower():
            case ".fit":
                match parse_garmin_fit_into_type(Path(filename)):
                    case FitTypes.ACTIVITY:
                        filetype = "activity"
                    case FitTypes.MONITORING:
                        filetype = "monitoring"
                    case FitTypes.SLEEP:
                        filetype = "sleep"
                    case FitTypes.HRV:
                        filetype = "hrv"
                    case FitTypes.COURSE:
                        filetype = "course"
            case ".gpx":
                filetype = "gpx"
        if filetype is None:
            raise ValueError(f"Could not detect filetype for file {filename}")
        _LOG.info(f"Detected filetype: {filetype}")
    _parse_file(filetype, filename, args.file_output)


def parse_wellness(args):
    fm = args.file_merge or args.file_inplace
    fo = args.file_output or args.file_inplace
    _parse_wellness(args.filenames, fm, fo)


def _parse_file(filetype: str, filename: str, into_file: str | None = None):
    if filename == "-":
        _LOG.info("Parsing stdin as %s...", filetype)
        sys.stderr.flush()
        content = sys.stdin.buffer.read()
    else:
        _LOG.info("Parsing file %s as %s...", filename, filetype)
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
        _LOG.info("Writing to output file (%s) ...", into_file)
        json = parsed_dict.model_dump_json()
        Path(into_file).write_text(json)


def _parse_wellness(filenames: list[str], merge_file: str | None = None, into_file: str | None = None):
    use_stdin = "-" in filenames
    filenames = [x for x in filenames if x != "-"]
    wellness = {}
    if merge_file is not None and Path(merge_file).exists():
        _LOG.info("Parsing merge file (%s) ...", merge_file)
        model_json = WellnessPayload.model_validate_json(Path(merge_file).read_text())
        merge_wellness_payloads(wellness, model_json.model_dump())
    if use_stdin:
        _LOG.info("Parsing stdin...")
        stdin_content = bytes_into_garmin_stream(sys.stdin.buffer.read())
        merge_wellness_payloads(wellness, parse_garmin_fit_into_payload_wellness(stdin_content))
    files = len(filenames)
    _LOG.info("Parsing files...")
    for i, f in enumerate(filenames, start=1):
        msg = f"({i}/{files}) Parsing file {f}: "
        try:
            f = Path(f)
            merge_wellness_payloads(wellness, parse_garmin_fit_into_payload_wellness(f))
            sys.stderr.write(f"\033[K{msg} OK!\r")
            sys.stderr.flush()
        except EmptyPayloadError as e:
            sys.stderr.write("\033[K")
            sys.stderr.flush()
            _LOG.warning("%s: %s!", msg, e)
    sys.stderr.write("\033[K")
    sys.stderr.flush()
    if into_file is None:
        json = WellnessPayload.model_validate(wellness).model_dump_json(indent=2)
        print(json)
    else:
        _LOG.info("Writing to output file (%s) ...", into_file)
        json = WellnessPayload.model_validate(wellness).model_dump_json()
        Path(into_file).write_text(json)
