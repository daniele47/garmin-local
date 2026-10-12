import logging
import random
from pathlib import Path

from ..cli.utils import read_maybe_compressed_text
from ..conversions.gpx_course import convert_course_into_gpx, convert_gpx_into_course
from ..parsers.garmin.course import parse_garmin_fit_into_payload_course
from ..parsers.gpx import parse_gpx_into_gpx_payload
from ..serializers.garmin.course import serialize_payload_course_into_course
from ..serializers.gpx import serialize_payload_gpx_into_gpx

_LOG = logging.getLogger(__name__)


def create_course(args):
    _LOG.info("Loading gpx file...")
    gpx_content = read_maybe_compressed_text(Path(args.src))
    gpx = parse_gpx_into_gpx_payload(gpx_content, validate=True)
    sport = args.sport
    sub_sport = args.sub_sport
    name = args.name or gpx.name or ("Course_" + str(random.randint(0, 100_000)))
    avg_speed = args.avg_speed
    _LOG.info("Converting to fit course file (sport: '%s', sub_sport: '%s', name: '%s', avg_speed: %.2fkm/h)...", sport, sub_sport, name, avg_speed)
    course = convert_gpx_into_course(gpx, sport=sport, sub_sport=sub_sport, name=name, avg_speed=avg_speed / 3.6)
    _LOG.info("Writing to fit file...")
    serialize_payload_course_into_course(course, into_file=Path(args.dst))


def create_gpx(args):
    _LOG.info("Loading course fit file...")
    course = parse_garmin_fit_into_payload_course(Path(args.src), validate=True)
    _LOG.info("Converting into gpx file...")
    gpx = convert_course_into_gpx(course)
    _LOG.info("Writing to gpx file...")
    serialize_payload_gpx_into_gpx(gpx, into_file=Path(args.dst))
