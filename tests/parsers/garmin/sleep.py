from garmin_local.api.wellness.sleep import SleepPayload
from garmin_local.parsers.garmin.sleep import parse_garmin_fit_into_payload_sleep

from ... import DATA_DIR


def test_parser_sleep():
    expected_file = DATA_DIR / "sleep.json"
    test_file = DATA_DIR / "sleep.fit"
    expected_api = SleepPayload.model_validate_json(expected_file.read_text())
    parsed_api = parse_garmin_fit_into_payload_sleep(test_file, validate=True)
    assert parsed_api == expected_api
