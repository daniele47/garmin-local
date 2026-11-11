import secrets
from datetime import UTC, datetime
from pathlib import Path

from garmin_fit_sdk import Encoder, Profile
from pydantic import validate_call

from ...api.fit.course import CoursePayload
from ...utils.convert import degrees_to_semicircles

used_serial_numbers: set[int] = set()


def unique_serial_number() -> int:
    while True:
        serial_number = secrets.randbits(32)
        if serial_number not in used_serial_numbers:
            used_serial_numbers.add(serial_number)
            return serial_number


@validate_call(validate_return=True)
def serialize_payload_course_into_course(payload: CoursePayload, into_file: Path | None = None) -> bytes | None:
    encoder = Encoder()

    # --- File ID (mandatory first message) ---
    encoder.on_mesg(
        Profile["mesg_num"]["FILE_ID"],
        {
            "type": "course",
            "manufacturer": "development",
            "product": 1,
            "serial_number": unique_serial_number(),
            "time_created": datetime.now(tz=UTC),
        },
    )

    # --- Course message ---
    encoder.on_mesg(
        Profile["mesg_num"]["COURSE"],
        {
            "sport": payload.sport,
            "sub_sport": payload.sub_sport,
            "name": payload.name,
        },
    )

    # --- Lap message ---
    encoder.on_mesg(
        Profile["mesg_num"]["LAP"],
        {
            "timestamp": payload.lap.time_range.start,
            "start_time": payload.lap.time_range.start,
            "total_elapsed_time": payload.lap.time_range.duration().total_seconds(),
            "total_timer_time": payload.lap.total_timer_time,
            "total_distance": payload.lap.total_distance,
            "total_ascent": payload.lap.total_ascent,
            "total_descent": payload.lap.total_descent,
            "avg_speed": payload.lap.avg_speed,
        },
    )

    # --- Records ---
    for point in payload.points:
        encoder.on_mesg(
            Profile["mesg_num"]["RECORD"],
            {
                "timestamp": point.timestamp,
                "position_lat": degrees_to_semicircles(point.latitude),
                "position_long": degrees_to_semicircles(point.longitude),
                "altitude": point.altitude,
                "distance": point.cum_distance,
                "speed": point.speed,
            },
        )

    # --- Course points (waypoints) ---
    for waypoint in payload.waypoints:
        encoder.on_mesg(
            Profile["mesg_num"]["COURSE_POINT"],
            {
                "timestamp": payload.lap.time_range.start,
                "position_lat": degrees_to_semicircles(waypoint.latitude),
                "position_long": degrees_to_semicircles(waypoint.longitude),
                "distance": waypoint.cum_distance,
                "name": waypoint.name,
                "type": waypoint.kind,
            },
        )

    result = encoder.close()
    if into_file is None:
        return result
    into_file.write_bytes(result)
