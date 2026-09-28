from garmin_local.api.wellness.monitoring import MonitoringPayload
from garmin_local.parsers.garmin.monitoring import parse_garmin_fit_into_payload_monitoring

from ... import DATA_DIR


def test_parser_monitoring():
    expected_file = DATA_DIR / "monitoring.json"
    test_file = DATA_DIR / "monitoring.fit"
    expected_api = MonitoringPayload.model_validate_json(expected_file.read_text())
    parsed_api = parse_garmin_fit_into_payload_monitoring(test_file, validate=True)
    assert parsed_api == expected_api
