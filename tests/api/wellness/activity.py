from pathlib import Path

from garmin_local.api.fit.activity import ActivityExtras, ActivityPayload

from ... import DATA_DIR


def test_activity_derive_missing():
    expected_file = DATA_DIR / "half_activity_derived.json"
    test_file = DATA_DIR / "half_activity.json"
    expected_api = ActivityPayload.model_validate_json(Path(expected_file).read_text())
    parsed_api = ActivityPayload.model_validate_json(Path(test_file).read_text())
    assert parsed_api != expected_api
    parsed_api = parsed_api.derive_missing()
    parsed_api.extras = ActivityExtras()
    parsed_api.sessions[0].extras = ActivityExtras()
    assert parsed_api == expected_api
