import logging
import sys
from pathlib import Path

from garmin_fit_sdk import Decoder, Stream

from ..cli.utils import read_maybe_compressed_text
from ..conversions.gpx_course import convert_course_into_gpx, convert_gpx_into_course
from ..parsers.garmin.course import parse_garmin_fit_into_payload_course
from ..parsers.gpx import parse_gpx_into_gpx_payload
from ..serializers.garmin.course import serialize_payload_course_into_course
from ..serializers.gpx import serialize_payload_gpx_into_gpx

_LOG = logging.getLogger(__name__)


def validate_courses(args):
    files = []
    for arg in args.src:
        path = Path(arg)
        if path.is_dir():
            files.extend(path.rglob("*.fit"))
        elif path.suffix.lower() == ".fit":
            files.append(path)

    # Deduplicate while preserving order
    files = list(dict.fromkeys(files))

    # iterate files
    total = len(files)
    seen_serial_numbers = {}
    _LOG.info("Validating %s course files...", total)
    for i, file in enumerate(files, start=1):
        _LOG.debug(f"({i}/{total}) Checking course file '{file.name}'...")

        stream = Stream.from_file(str(file))
        decoder = Decoder(stream)
        messages, errors = decoder.read()
        if errors:
            _LOG.error("Error parsing course file: %s", ", ".join(str(e) for e in errors))
            sys.exit(1)

        serial_number = messages.get("file_id_mesgs", [])[0]["serial_number"]
        if serial_number in seen_serial_numbers:
            _LOG.error("Duplicated serial number (%d) found in '%s' and '%s'", serial_number, seen_serial_numbers[serial_number], file)
            sys.exit(1)
        seen_serial_numbers[serial_number] = file


def create_course(args):
    files = []
    for file in args.src:
        path = Path(file)
        if path.is_dir():
            files.extend(path.rglob("*.gpx"))
        else:
            files.append(path)
    files = list(dict.fromkeys(files))

    nfiles = len(files)
    replace_msg = " (replacing gpx files)" if args.replace else ""
    _LOG.info("Converting %d files%s...", nfiles, replace_msg)
    for i, file in enumerate(files, start=1):
        path = Path(file)
        dst = path.with_suffix(".fit")
        sport = args.sport
        sub_sport = args.sub_sport
        name = path.name.split(".")[0]
        avg_speed = args.avg_speed
        _LOG.debug(
            "(%d/%d) Converting '%s' into fit file '%s' ('%s', '%s', '%s', %.2fkm/h)...",
            i,
            nfiles,
            path,
            dst,
            name,
            sport,
            sub_sport,
            avg_speed,
        )

        gpx_content = read_maybe_compressed_text(path)
        gpx = parse_gpx_into_gpx_payload(gpx_content, validate=True)
        course = convert_gpx_into_course(gpx, sport=sport, sub_sport=sub_sport, name=name, avg_speed=avg_speed / 3.6)
        serialize_payload_course_into_course(course, into_file=dst)
        if args.replace:
            path.unlink(missing_ok=True)


def create_gpx(args):
    files = []
    for file in args.src:
        path = Path(file)
        if path.is_dir():
            files.extend(path.rglob("*.fit"))
        else:
            files.append(path)
    files = list(dict.fromkeys(files))

    nfiles = len(files)
    replace_msg = " (replacing fit files)" if args.replace else ""
    _LOG.info("Converting %d files%s...", nfiles, replace_msg)
    for i, file in enumerate(files, start=1):
        path = Path(file)
        dst = path.with_suffix(".gpx")
        _LOG.debug("(%d/%d) Converting '%s' into gpx file '%s'...", i, nfiles, path, dst)
        course = parse_garmin_fit_into_payload_course(path, validate=True)
        gpx = convert_course_into_gpx(course)
        serialize_payload_gpx_into_gpx(gpx, into_file=dst)
        if args.replace:
            path.unlink(missing_ok=True)
