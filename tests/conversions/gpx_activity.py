from garmin_local.api.fit.activity import ActivityPayload
from garmin_local.api.gpx import GpxPayload
from garmin_local.conversions.gpx_activity import convert_activity_into_gpx, convert_gpx_into_activity

from .. import DATA_DIR

GPX_FILE = DATA_DIR / "simple.json"
ACTIVITY_FILE = DATA_DIR / "simple-activity.json"


def load_api() -> tuple[GpxPayload, ActivityPayload]:
    gpx = GpxPayload.model_validate_json(GPX_FILE.read_text())
    activity = ActivityPayload.model_validate_json(ACTIVITY_FILE.read_text())
    return gpx, activity


def test_conversion_activity_into_gpx():
    gpx, activity = load_api()
    gpx_from_activity = convert_activity_into_gpx(activity)
    gpx.waypoints = []
    gpx.name = None
    assert gpx == gpx_from_activity


def test_conversion_gpx_into_activity():
    gpx, activity = load_api()
    activity_from_gpx = convert_gpx_into_activity(gpx, "running")
    assert activity == activity_from_gpx
