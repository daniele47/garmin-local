#!/bin/env python

from datetime import datetime, timedelta, timezone
from math import asin, cos, radians, sin, sqrt

from garmin_fit_sdk import Encoder, Profile


def haversine_m(lat1, lon1, lat2, lon2):
    """Horizontal distance between two WGS84 coordinates, in meters."""
    R = 6_371_000.0

    lat1 = radians(lat1)
    lat2 = radians(lat2)
    dlat = lat2 - lat1
    dlon = radians(lon2 - lon1)

    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2

    return 2 * R * asin(sqrt(a))


def semicircles(degrees):
    """
    Convert degrees to FIT's signed 32-bit semicircle representation.
    """
    return round(degrees * (2**31 / 180.0))


def create_course(
    points,
    output_path,
    name,
    sport="cycling",
    serial_number=12345678,
):
    if not points:
        raise ValueError("Course must contain at least one point")

    # FIT timestamps in a course are primarily used as relative offsets.
    # One second between points is perfectly adequate if we don't have
    # meaningful timing information.
    start_time = datetime.now(timezone.utc)

    mesgs = []

    # ------------------------------------------------------------------
    # File ID
    # ------------------------------------------------------------------

    mesgs.append(
        {
            "mesg_num": Profile["mesg_num"]["FILE_ID"],
            "type": "course",
            "manufacturer": "development",
            "product": 0,
            "serial_number": serial_number,
            "time_created": start_time,
        }
    )

    # ------------------------------------------------------------------
    # Course metadata
    # ------------------------------------------------------------------

    mesgs.append(
        {
            "mesg_num": Profile["mesg_num"]["COURSE"],
            "name": name,
            "sport": sport,
            # Optional. This is the navigation capability bit.
            # You can omit this entirely if you don't care about it.
            "capabilities": 0x00000200,
        }
    )

    # ------------------------------------------------------------------
    # Calculate cumulative distance
    # ------------------------------------------------------------------

    distances = [0.0]

    for prev, cur in zip(points, points[1:]):
        distance = haversine_m(
            prev["lat"],
            prev["lon"],
            cur["lat"],
            cur["lon"],
        )
        distances.append(distances[-1] + distance)

    total_distance = distances[-1]

    # ------------------------------------------------------------------
    # Lap
    # ------------------------------------------------------------------

    # One second per point for synthetic timing.
    # If you have actual timing, replace this with your real duration.
    elapsed_seconds = max(0, len(points) - 1)

    end_time = start_time + timedelta(seconds=elapsed_seconds)

    first = points[0]
    last = points[-1]

    mesgs.append(
        {
            "mesg_num": Profile["mesg_num"]["LAP"],
            "message_index": 0,
            "start_time": start_time,
            "timestamp": end_time,
            "total_elapsed_time": elapsed_seconds,
            "total_timer_time": elapsed_seconds,
            "total_distance": total_distance,
            "start_position_lat": semicircles(first["lat"]),
            "start_position_long": semicircles(first["lon"]),
            "end_position_lat": semicircles(last["lat"]),
            "end_position_long": semicircles(last["lon"]),
        }
    )

    # ------------------------------------------------------------------
    # Timer start
    # ------------------------------------------------------------------

    mesgs.append(
        {
            "mesg_num": Profile["mesg_num"]["EVENT"],
            "timestamp": start_time,
            "event": "timer",
            "event_type": "start",
        }
    )

    # ------------------------------------------------------------------
    # Records
    # ------------------------------------------------------------------

    for i, (point, distance) in enumerate(zip(points, distances)):
        timestamp = start_time + timedelta(seconds=i)

        record = {
            "mesg_num": Profile["mesg_num"]["RECORD"],
            "timestamp": timestamp,
            "position_lat": semicircles(point["lat"]),
            "position_long": semicircles(point["lon"]),
            "distance": distance,
        }

        if point.get("altitude") is not None:
            record["altitude"] = point["altitude"]

        # If you have target speed, you can also do:
        #
        # if point.get("speed") is not None:
        #     record["speed"] = point["speed"]

        mesgs.append(record)

    # ------------------------------------------------------------------
    # Timer stop
    # ------------------------------------------------------------------

    mesgs.append(
        {
            "mesg_num": Profile["mesg_num"]["EVENT"],
            "timestamp": end_time,
            "event": "timer",
            "event_type": "stop_disable_all",
        }
    )

    # ------------------------------------------------------------------
    # Encode
    # ------------------------------------------------------------------

    encoder = Encoder()

    for mesg in mesgs:
        encoder.write_mesg(mesg)

    data = encoder.close()

    with open(output_path, "wb") as f:
        f.write(data)

    return output_path


points = [
    {"lat": 45.12300, "lon": 9.45600, "altitude": 123.4},
    {"lat": 45.12350, "lon": 9.45680, "altitude": 124.1},
    {"lat": 45.12420, "lon": 9.45750, "altitude": 125.7},
    {"lat": 45.12500, "lon": 9.45820, "altitude": 127.2},
]

create_course(
    points,
    "my_course.fit",
    name="My Fucking Course",
    sport="cycling",
)
