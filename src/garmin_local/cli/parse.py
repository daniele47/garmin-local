import logging
from pathlib import Path

from garmin_fit_sdk import Stream

from ..api.wellness import WellnessPayload, merge_wellness_payloads
from ..api.wellness.activity import ActivityPayload
from ..api.wellness.hrv import HrvPayload
from ..api.wellness.monitoring import MonitoringPayload
from ..api.wellness.sleep import SleepPayload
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
            case ".json":
                filetype = "json"
        if filetype is None:
            raise ValueError(f"Could not detect filetype for file {filename}")
        _LOG.info(f"Detected filetype: {filetype}")
    fo = args.file_output
    if fo is not None:
        fo = Path(fo)
    _parse_file(filetype, Path(filename), fo, args.derive_missing)


def parse_wellness(args):
    into_file = None if args.file_output is None else Path(args.file_output)

    # accumulate into wellness dict
    parsed_wellness = {}
    nfiles = len(args.filename)
    for i, file in enumerate(args.filename, start=1):
        content = Path(file).read_text()
        try:
            merge_wellness_payloads(parsed_wellness, WellnessPayload.model_validate_json(content).model_dump())
            _LOG.debug("(%d/%d) Parsed json file '%s': OK!", i, nfiles, file)
        except EmptyPayloadError as e:
            _LOG.warning("(%d/%d) Failed to parse file %s: %s", i, nfiles, file, e)

    # validate final result
    parsed_wellness = WellnessPayload.model_validate(parsed_wellness)

    # derive missing if requested
    if args.derive_missing:
        for activity in parsed_wellness.activity:
            activity.derive_missing()

    # output parsed result to stdout or file
    if into_file is None:
        json = parsed_wellness.model_dump_json(indent=2)
        print(json)
    else:
        _LOG.info("Writing to output file (%s) ...", into_file)
        json = parsed_wellness.model_dump_json()
        into_file.write_text(json)


def _parse_file(filetype: str, filename: Path, into_file: Path | None = None, derive_missing: bool = False):
    _LOG.info("Parsing file %s as %s...", filename, filetype)
    content = filename.read_bytes()

    # check for empty json file (aka with only {})
    # NOTE: checks only small files, since this isn't free
    if filetype.startswith("json") and len(content) <= 10 and content.decode("utf-8").strip() == "{}":
        _LOG.warning("Parsed json file is empty!")
        if into_file is None:
            print("{}")
        else:
            _LOG.info("Writing to output file (%s) ...", into_file)
            into_file.write_text("{}")
        return

    parsed_dict = None
    try:
        match filetype:
            case "activity":
                content = Stream.from_byte_array(bytearray(content))
                parsed_dict = parse_garmin_fit_into_payload_activity(content, validate=True)
                if derive_missing:
                    _LOG.info("deriving missing for activity payload")
                    parsed_dict.derive_missing()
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
            case "json-activity":
                parsed_dict = ActivityPayload.model_validate_json(content.decode("utf-8"))
                if derive_missing:
                    _LOG.info("deriving missing for activity payload")
                    parsed_dict.derive_missing()
            case "json-hrv":
                parsed_dict = HrvPayload.model_validate_json(content.decode("utf-8"))
            case "json-monitoring":
                parsed_dict = MonitoringPayload.model_validate_json(content.decode("utf-8"))
            case "json-sleep":
                parsed_dict = SleepPayload.model_validate_json(content.decode("utf-8"))
            case "json-wellness":
                parsed_dict = WellnessPayload.model_validate_json(content.decode("utf-8"))
                if derive_missing:
                    _LOG.info("deriving missing for activities in wellness payload")
                    for activity in parsed_dict:
                        activity.derive_missing()
            case "json":
                # ordered based on how relevant each type i think is
                for p, t in (
                    (WellnessPayload, "json-wellness"),
                    (ActivityPayload, "json-activity"),
                    (MonitoringPayload, "json-monitoring"),
                    (SleepPayload, "json-sleep"),
                    (HrvPayload, "json-hrv"),
                ):
                    try:
                        parsed_dict = p.model_validate_json(content.decode("utf-8"))
                        _LOG.info("Detected type %s", t)
                        match t:
                            case "json-activity":
                                if derive_missing:
                                    _LOG.info("deriving missing for activity payload")
                                    parsed_dict.derive_missing()
                            case "json-wellness":
                                _LOG.info("deriving missing for activities in wellness payload")
                                for activity in parsed_dict:
                                    activity.derive_missing()
                        break
                    except Exception:
                        _LOG.debug("Failed to parse file as %s", t)
    except EmptyPayloadError:
        _LOG.warning("Parsed file is empty!")
        if into_file is None:
            print("{}")
        else:
            _LOG.info("Writing to output file (%s) ...", into_file)
            into_file.write_text("{}")
        return
    if into_file is None:
        json = parsed_dict.model_dump_json(indent=2)
        print(json)
    else:
        _LOG.info("Writing to output file (%s) ...", into_file)
        json = parsed_dict.model_dump_json()
        into_file.write_text(json)
