from pydantic import validate_call


from ..api.fit.course import CoursePayload
from ..api.gpx import GpxPayload
from ..api.shared.values import Sport, SubSport
from ..utils.ops import insert_with_crash_on_conflict


@validate_call(validate_return=True)
def convert_course_into_gpx(course: CoursePayload) -> GpxPayload:
    # points = []
    # for timestamp, point in course.points.items():
    #     if point.latitude is not None and point.longitude is not None:
    #         points.append({"latitude": point.latitude, "longitude": point.longitude, "altitude": point.altitude, "timestamp": timestamp})
    # return {"points": points}


@validate_call(validate_return=True)
def convert_gpx_into_course(gpx: GpxPayload, sport: Sport, sub_sport:SubSport) -> CoursePayload:
    # points = {}
    # for point in gpx.points:
    #     insert_with_crash_on_conflict(points, point.timestamp, {"latitude": point.latitude, "longitude": point.longitude, "altitude": point.altitude})
    # first = gpx.points[0].timestamp
    # last = gpx.points[-1].timestamp
    # time_range = {"start": first, "end": last}
    # return {"points": points, "sessions": [{"time_range": time_range, "sport": sport}]}
