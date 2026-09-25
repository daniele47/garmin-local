from pydantic import validate_call

from garmin_local.api.shared.values import Sport

from ..api.gpx import GpxPayload
from ..api.wellness.activity import ActivityPayload
from ..utils.ops import insert_with_crash_on_conflict


@validate_call(validate_return=True)
def convert_activity_into_gpx(activity: ActivityPayload) -> GpxPayload:
    points = []
    for timestamp, point in activity.points.items():
        if point.latitude is not None and point.longitude is not None:
            points.append({"latitude": point.latitude, "longitude": point.longitude, "altitude": point.altitude, "timestamp": timestamp})
    if not points:
        raise EmptyPayloadError("No points specified in activity api!")
    return {"points": points}


@validate_call(validate_return=True)
def convert_gpx_into_activity(gpx: GpxPayload, sport: Sport) -> ActivityPayload:
    points = {}
    for point in gpx.points:
        insert_with_crash_on_conflict(points, point.timestamp, {"latitude": point.latitude, "longitude": point.longitude, "altitude": point.altitude})
    first = gpx.points[0].timestamp
    last = gpx.points[-1].timestamp
    time_range = {"start": first, "end": last}
    return {"points": points, "sessions": [{"time_range": time_range, "sport": sport}]}
