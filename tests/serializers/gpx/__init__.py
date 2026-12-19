from pathlib import Path

from garmin_local.api.gpx import GpxPayload
from garmin_local.serializers.gpx import serialize_payload_gpx_into_gpx

from ... import DATA_DIR


def test_serializer_gpx():
    expected_file = DATA_DIR / "simple.json"
    actual_file = DATA_DIR / "simple.gpx"
    expected_api = GpxPayload.model_validate_json(expected_file.read_text())
    expected_gpx = Path(actual_file).read_text().rstrip()
    actual_gpx = serialize_payload_gpx_into_gpx(expected_api)
    assert expected_gpx.strip() == actual_gpx.strip()
