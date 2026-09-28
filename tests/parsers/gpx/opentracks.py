from garmin_local.api.wellness.activity import ActivityPayload
from garmin_local.parsers.gpx.opentracks import parse_opentracks_gpx_into_activity_payload

from ... import DATA_DIR


def test_parser_gpx():
    expected_file = DATA_DIR / "opentracks.json"
    test_file = DATA_DIR / "opentracks.gpx"
    expected_api = ActivityPayload.model_validate_json(expected_file.read_text())
    parsed_api = parse_opentracks_gpx_into_activity_payload(test_file, validate=True)
    assert parsed_api == expected_api
