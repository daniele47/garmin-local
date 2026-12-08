from garmin_local.api.fit.hrv import HrvPayload
from garmin_local.parsers.garmin.hrv import parse_garmin_fit_into_payload_hrv

from ... import DATA_DIR


def test_parser_hrv():
    expected_file = DATA_DIR / "hrv.json"
    test_file = DATA_DIR / "hrv.fit"
    expected_api = HrvPayload.model_validate_json(expected_file.read_text())
    parsed_api = parse_garmin_fit_into_payload_hrv(test_file, validate=True)
    assert parsed_api.model_dump_json(indent=2) == expected_api.model_dump_json(indent=2)
