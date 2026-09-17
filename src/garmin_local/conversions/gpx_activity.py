from pydantic import validate_call

from ..api.gpx import GpxPayload
from ..api.wellness.activity import ActivityPayload


@validate_call(validate_return=True)
def convert_activity_into_gpx(activity: ActivityPayload) -> GpxPayload:
    points = []
    for point in activity.points:
        if point.latitude is not None and point.longitude is not None:
            points.append(
                {
                    "latitude": point.latitude,
                    "longitude": point.longitude,
                    "altitude": point.altitude,
                    "timestamp": point.timestamp,
                }
            )
    return {"points": points}


@validate_call(validate_return=True)
def convert_gpx_into_activity(gpx: GpxPayload) -> ActivityPayload:
    pass
