from garmin_local.api.wellness.activity import ActivityPayload
from garmin_local.parsers.garmin.activity import parse_garmin_fit_into_payload_activity

from ... import DATA_DIR


def test_parser_activity():
    expected_file = DATA_DIR / "activity.json"
    test_file = DATA_DIR / "activity.fit"
    expected_api = ActivityPayload.model_validate_json(expected_file.read_text())
    parsed_api = parse_garmin_fit_into_payload_activity(test_file, validate=True)
    assert parsed_api == expected_api
