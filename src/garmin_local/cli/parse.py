import logging
from pathlib import Path

from garmin_fit_sdk import Stream

from ..api.wellness import WellnessPayload, merge_wellness_payloads
from ..errors import EmptyPayloadError
from ..parsers.garmin import FitTypes, parse_garmin_fit_into_type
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
            case ".gpx":
                filetype = "gpx"
        if filetype is None:
            raise ValueError(f"Could not detect filetype for file {filename}")
        _LOG.info(f"Detected filetype: {filetype}")
    fo = args.file_output
    if fo is not None:
        fo = Path(fo)
    _parse_file(filetype, Path(filename), fo)


def parse_wellness(args):
    fm = args.file_merge or args.file_inplace
    fo = args.file_output or args.file_inplace
    if fm is not None:
        fm = Path(fm)
    if fo is not None:
        fo = Path(fo)
    _parse_wellness([Path(i) for i in args.filenames], fm, fo, derive_missing=args.derive_missing)


def _parse_file(filetype: str, filename: Path, into_file: Path | None = None):
    _LOG.info("Parsing file %s as %s...", filename, filetype)
    content = filename.read_bytes()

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
        case "gpx":
            content = content.decode("utf-8")
            parsed_dict = parse_gpx_into_gpx_payload(content, validate=True)
    if into_file is None:
        json = parsed_dict.model_dump_json(indent=2)
        print(json)
    else:
        _LOG.info("Writing to output file (%s) ...", into_file)
        json = parsed_dict.model_dump_json()
        into_file.write_text(json)
