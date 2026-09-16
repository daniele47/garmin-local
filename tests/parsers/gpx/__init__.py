from datetime import datetime, timezone
from io import StringIO

from garmin_local.api.gpx import GpxPayload
from garmin_local.parsers.gpx import parse_gpx_into_gpx_payload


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
    actual = """<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="test" xmlns="http://www.topografix.com/GPX/1/1">
    <trk>
        <trkseg>
            <trkpt lat="45.4642" lon="9.1900">
                <ele>120.5</ele>
                <time>2026-09-16T10:00:00Z</time>
            </trkpt>
            <trkpt lat="45.4643" lon="9.1901">
                <ele>121.0</ele>
                <time>2026-09-16T10:00:05Z</time>
            </trkpt>
            <trkpt lat="45.4644" lon="9.1902">
                <ele>121.5</ele>
                <time>2026-09-16T10:00:10Z</time>
            </trkpt>
            <trkpt lat="45.4645" lon="9.1903">
                <ele>122.0</ele>
                <time>2026-09-16T10:00:15Z</time>
            </trkpt>
            <trkpt lat="45.4646" lon="9.1904">
                <ele>122.5</ele>
                <time>2026-09-16T10:00:20Z</time>
            </trkpt>
        </trkseg>
    </trk>
</gpx>
    """
    expected_api = GpxPayload.model_validate(expected)
    parsed_api: GpxPayload = parse_gpx_into_gpx_payload(StringIO(actual), validate=True)
    assert parsed_api == expected_api
