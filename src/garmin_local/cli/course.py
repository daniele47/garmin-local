from pathlib import Path

from garmin_local.conversions.gpx_course import convert_gpx_into_course

from ..cli.utils import read_maybe_compressed_text
from ..parsers.gpx import parse_gpx_into_gpx_payload
from ..serializers.garmin.course import serialize_payload_course_into_course


def create_course(args):
    gpx_content = read_maybe_compressed_text(Path(args.src))
    gpx = parse_gpx_into_gpx_payload(gpx_content, validate=True)
    course = convert_gpx_into_course(gpx, sport="cycling", sub_sport="gravel_cycling", name=gpx.name or "-", avg_speed=25.0 / 3.6)
    serialize_payload_course_into_course(course, into_file=Path(args.dst))
