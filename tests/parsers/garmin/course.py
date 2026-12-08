from garmin_local.api.fit.course import CoursePayload
from garmin_local.parsers.garmin.course import parse_garmin_fit_into_payload_course

from ... import DATA_DIR


def test_serializer_course_roundtrip():
    expected_file = DATA_DIR / "course.json"
    actual_file = DATA_DIR / "course.fit"

    expected_api = CoursePayload.model_validate_json(expected_file.read_text())
    actual_api = parse_garmin_fit_into_payload_course(actual_file.read_bytes(), validate=True)

    assert actual_api == expected_api
