from garmin_local.api.gpx import GpxPayload
from garmin_local.parsers.gpx import parse_gpx_into_gpx_payload
from garmin_local.serializers.gpx import serialize_payload_gpx_into_gpx

from ... import DATA_DIR


def test_serializer_gpx():
    expected_file = DATA_DIR / "simple.json"
    expected_api = GpxPayload.model_validate_json(expected_file.read_text())
    actual_gpx = serialize_payload_gpx_into_gpx(expected_api)
    actual_api = parse_gpx_into_gpx_payload(actual_gpx, validate=True)
    assert actual_api == expected_api
