from garmin_local.api.fit.course import CoursePayload
from garmin_local.parsers.garmin.course import parse_garmin_fit_into_payload_course
from garmin_local.serializers.garmin.course import serialize_payload_course_into_course

from ... import DATA_DIR


def test_serializer_course_roundtrip():
    expected_file = DATA_DIR / "course.json"
    actual_file = DATA_DIR / "course.fit"

    expected_api = CoursePayload.model_validate_json(expected_file.read_text())
    actual_api = parse_garmin_fit_into_payload_course(actual_file.read_bytes(), validate=True)

    # serialize and reparse (cannot test directly on serialization result)
    serialized_pass = serialize_payload_course_into_course(actual_api)
    actual_api = parse_garmin_fit_into_payload_course(serialized_pass, validate=True)

    assert actual_api == expected_api
