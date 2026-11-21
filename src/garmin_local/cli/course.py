import logging
import sys
from pathlib import Path

from garmin_fit_sdk import Decoder, Encoder, Profile, Stream

from ..cli.utils import read_maybe_compressed_text
from ..conversions.gpx_course import convert_course_into_gpx, convert_gpx_into_course
from ..parsers.garmin.course import parse_garmin_fit_into_payload_course
from ..parsers.gpx import parse_gpx_into_gpx_payload
from ..serializers.garmin.course import serialize_payload_course_into_course
from ..serializers.gpx import serialize_payload_gpx_into_gpx

_LOG = logging.getLogger(__name__)

import secrets


def _replace_serial_number(file: Path, used_serial_numbers: set[int]) -> int:
    # Generate a unique serial number
    while True:
        serial_number = secrets.randbits(32)
        if serial_number not in used_serial_numbers:
            break
    encoder = Encoder()

    def mesg_listener(mesg_num, message):
        if mesg_num == Profile["mesg_num"]["FILE_ID"]:
            message["serial_number"] = serial_number
        encoder.on_mesg(mesg_num, message)

    # Decode and re-encode, preserving original message order
    decoder = Decoder(Stream.from_file(str(file)))
    _, errors = decoder.read(mesg_listener=mesg_listener, field_description_listener=encoder.add_developer_field)
    if errors:
        raise RuntimeError(f"Error rewriting FIT file '{file}': {errors}")
    # Write to a temporary file first
    tmp = file.with_suffix(file.suffix + ".tmp")
    tmp.write_bytes(encoder.close())
    tmp.replace(file)

    return serial_number


def _replace_course_name(file: Path) -> str:
    course_name = file.stem
    encoder = Encoder()

    def mesg_listener(mesg_num, message):
        if mesg_num == Profile["mesg_num"]["COURSE"]:
            message["name"] = course_name
        encoder.on_mesg(mesg_num, message)

    # Decode and re-encode, preserving original message order
    decoder = Decoder(Stream.from_file(str(file)))
    _, errors = decoder.read(mesg_listener=mesg_listener, field_description_listener=encoder.add_developer_field)
    if errors:
        raise RuntimeError(f"Error rewriting FIT file '{file}': {errors}")

    # Write to a temporary file first
    tmp = file.with_suffix(file.suffix + ".tmp")
    tmp.write_bytes(encoder.close())
    tmp.replace(file)

    return course_name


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

    # check all files have different names (mandatory requirement, won't be auto-fixed!)
    basenames = set()
    for file in files:
        basename = file.stem
        if basename in basenames:
            _LOG.error("Duplicated course name: '%s'", basename)
            sys.exit(1)
        basenames.add(basename)

    for i, file in enumerate(files, start=1):
        _LOG.debug(f"({i}/{total}) Checking course file '{file.name}'...")

        stream = Stream.from_file(str(file))
        decoder = Decoder(stream)
        messages, errors = decoder.read()
        if errors:
            _LOG.error("Error parsing course file: %s", ", ".join(str(e) for e in errors))
            sys.exit(1)

        # validate serial number
        rerun_msg = "Rerun with --rewrite flag to fix!"
        file_id_mesgs = messages.get("file_id_mesgs", [])
        if not file_id_mesgs:
            _LOG.error("No FILE_ID message found in '%s'!", file)
            sys.exit(1)
        serial_number = file_id_mesgs[0].get("serial_number")
        if serial_number is None or serial_number in seen_serial_numbers:
            if serial_number is not None and not args.rewrite:
                _LOG.error(
                    "Duplicated serial number (%d) found in '%s' and '%s'! %s", serial_number, seen_serial_numbers[serial_number], file, rerun_msg
                )
                sys.exit(1)
            if serial_number is None and not args.rewrite:
                _LOG.error("Missing serial number in '%s'! %s", file, rerun_msg)
                sys.exit(1)
            old_serial_number = serial_number
            serial_number = _replace_serial_number(file, set(seen_serial_numbers))
            _LOG.warning("Updated serial number in '%s': %s -> %s", file, old_serial_number, serial_number)
        seen_serial_numbers[serial_number] = file

        # validate name
        course_mesgs = messages.get("course_mesgs", [])
        if not course_mesgs:
            _LOG.error("No COURSE message found in '%s'!", file)
            sys.exit(1)

        course_name = course_mesgs[0].get("name")
        file_name = file.stem

        if course_name != file_name:
            if not args.rewrite:
                _LOG.error("Course name mismatch in '%s': filename is '%s', but course name is '%s'! %s", file, file_name, course_name, rerun_msg)
                sys.exit(1)
            _replace_course_name(file)
            _LOG.warning("Updated course name in '%s': '%s' -> '%s'", file, course_name, file_name)


def create_course(args):
    files = []
    for file in args.src:
        path = Path(file)
        if path.is_dir():
            files.extend(path.rglob("*.gpx"))
        else:
            files.append(path)
    files = list(dict.fromkeys(files))

    # filter out files with conversion already present
    if not args.overwrite:
        dst_dir = Path(args.dst_dir) if args.dst_dir is not None else None
        files = [f for f in files if not ((dst_dir if dst_dir is not None else f.parent) / (f.stem + ".fit")).exists()]

    nfiles = len(files)
    replace_msg = " (replacing gpx files)" if args.replace else ""
    _LOG.info("Converting %d files%s...", nfiles, replace_msg)
    for i, file in enumerate(files, start=1):
        path = Path(file)
        basename = path.stem + ".fit"
        dst_dir = path.parent if args.dst_dir is None else Path(args.dst_dir)
        dst = dst_dir / basename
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

    # filter out files with conversion already present
    if not args.overwrite:
        dst_dir = Path(args.dst_dir) if args.dst_dir is not None else None
        files = [f for f in files if not ((dst_dir if dst_dir is not None else f.parent) / (f.stem + ".gpx")).exists()]

    nfiles = len(files)
    replace_msg = " (replacing fit files)" if args.replace else ""
    _LOG.info("Converting %d files%s...", nfiles, replace_msg)
    for i, file in enumerate(files, start=1):
        path = Path(file)
        basename = path.stem + ".gpx"
        dst_dir = path.parent if args.dst_dir is None else Path(args.dst_dir)
        dst = dst_dir / basename
        _LOG.debug("(%d/%d) Converting '%s' into gpx file '%s'...", i, nfiles, path, dst)
        course = parse_garmin_fit_into_payload_course(path, validate=True)
        gpx = convert_course_into_gpx(course)
        serialize_payload_gpx_into_gpx(gpx, into_file=dst)
        if args.replace:
            path.unlink(missing_ok=True)
