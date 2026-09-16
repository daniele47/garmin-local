from datetime import datetime, timezone

from garmin_local.api.gpx import GpxPayload
from garmin_local.parsers.gpx import parse_gpx_into_gpx_payload

from ... import DATA_DIR


def test_parser_gpx():
    expected = {
        "points": [
            {"latitude": 45.4642, "longitude": 9.1900, "elevation": 120.5, "timestamp": datetime(2026, 9, 16, 10, 0, 0, tzinfo=timezone.utc)},
            {"latitude": 45.4643, "longitude": 9.1901, "elevation": 121.0, "timestamp": datetime(2026, 9, 16, 10, 0, 5, tzinfo=timezone.utc)},
            {"latitude": 45.4644, "longitude": 9.1902, "elevation": 121.5, "timestamp": datetime(2026, 9, 16, 10, 0, 10, tzinfo=timezone.utc)},
            {"latitude": 45.4645, "longitude": 9.1903, "elevation": 122.0, "timestamp": datetime(2026, 9, 16, 10, 0, 15, tzinfo=timezone.utc)},
            {"latitude": 45.4646, "longitude": 9.1904, "elevation": 122.5, "timestamp": datetime(2026, 9, 16, 10, 0, 20, tzinfo=timezone.utc)},
        ]
    }
    test_file = DATA_DIR / "full.gpx"
    expected_api = GpxPayload.model_validate(expected)
    parsed_api: GpxPayload = parse_gpx_into_gpx_payload(test_file, validate=True)
    assert parsed_api == expected_api
