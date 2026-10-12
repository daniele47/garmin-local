import logging
from datetime import timedelta

from pydantic import ConfigDict, validate_call

from garmin_local.api.fit.course import CoursePayload
from garmin_local.utils.convert import semicircles_to_degrees

from . import FitInput, parse_garmin_fit_into_raw_dict

_LOG = logging.getLogger(__name__)


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_garmin_fit_into_payload_course(fit_input: FitInput, validate: bool = False) -> dict | CoursePayload:
    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    result = {}

    course_msg = fit_input["course_mesgs"][0]
    lap_msg = fit_input["lap_mesgs"][0]
    record_msgs = fit_input["record_mesgs"]
    course_point_msgs = fit_input.get("course_point_mesgs", [])

    # --- Course ---
    result = {
        "name": course_msg["name"],
        "sport": course_msg["sport"],
        "sub_sport": course_msg["sub_sport"],
    }

    # --- Points ---
    points = []
    for rec in record_msgs:
        points.append(
            {
                "latitude": semicircles_to_degrees(rec["position_lat"]),
                "longitude": semicircles_to_degrees(rec["position_long"]),
                "cum_distance": rec["distance"],
                "altitude": rec["altitude"],
                "timestamp": rec["timestamp"],
                "speed": rec.get("speed", 0.0),
            }
        )
    result["points"] = points

    # --- Waypoints ---
    waypoints = []
    for cp in course_point_msgs:
        waypoints.append(
            {
                "latitude": semicircles_to_degrees(cp["position_lat"]),
                "longitude": semicircles_to_degrees(cp["position_long"]),
                "cum_distance": cp["distance"],
                "name": cp["name"],
                "kind": cp["type"],
            }
        )
    result["waypoints"] = waypoints

    # --- Lap ---
    result["lap"] = {
        "time_range": {
            "start": lap_msg["start_time"],
            "end": lap_msg["start_time"] + timedelta(seconds=lap_msg["total_elapsed_time"]),
        },
        "total_timer_time": lap_msg["total_timer_time"],
        "avg_speed": lap_msg["avg_speed"],
        "total_distance": lap_msg["total_distance"],
        "total_ascent": lap_msg["total_ascent"],
        "total_descent": lap_msg["total_descent"],
    }

    if validate:
        return CoursePayload.model_validate(result)
    return result
