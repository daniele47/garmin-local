from garmin_local.api.gpx import GpxPayload
from garmin_local.parsers.gpx import parse_gpx_into_gpx_payload

from ... import DATA_DIR


def test_parser_gpx():
    expected_file = DATA_DIR / "simple.json"
    test_file = DATA_DIR / "simple.gpx"
    expected_api = GpxPayload.model_validate_json(expected_file.read_text())
    parsed_api: GpxPayload = parse_gpx_into_gpx_payload(test_file, validate=True)
    assert parsed_api == expected_api
