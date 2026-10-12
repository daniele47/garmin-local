from garmin_local.api.fit.course import CoursePayload
from garmin_local.api.gpx import GpxPayload
from garmin_local.conversions.gpx_course import convert_course_into_gpx, convert_gpx_into_course

from .. import DATA_DIR

GPX_FILE = DATA_DIR / "simple.json"
COURSE_FILE = DATA_DIR / "simple-course.json"


def load_api() -> tuple[GpxPayload, CoursePayload]:
    gpx = GpxPayload.model_validate_json(GPX_FILE.read_text())
    course = CoursePayload.model_validate_json(COURSE_FILE.read_text())
    return gpx, course


def test_conversion_course_into_gpx():
    gpx, course = load_api()
    gpx_from_course = convert_course_into_gpx(course)
    for p in gpx.points:
        p.timestamp = None
    gpx_waypoints = len(gpx.waypoints)
    gpx.waypoints = []
    assert gpx == gpx_from_course
    assert len(gpx_from_course.waypoints) == gpx_waypoints


def test_conversion_gpx_into_course():
    gpx, course = load_api()
    course_from_gpx = convert_gpx_into_course(gpx, "cycling", "generic", "NYC", 20 / 3.6)
    assert course == course_from_gpx
