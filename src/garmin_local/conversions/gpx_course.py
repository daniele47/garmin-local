from datetime import UTC, datetime, timedelta

from gpxpy.geo import haversine_distance
from pydantic import validate_call

from garmin_local.api.shared.time_range import TimeRange

from ..api.fit.course import CoursePayload, Lap, TrackPoint
from ..api.gpx import GpxPayload, GpxPoint, GpxWayPoint
from ..api.shared.values import MetersPerSecond, Sport, SubSport


@validate_call(validate_return=True)
def convert_course_into_gpx(course: CoursePayload) -> GpxPayload:
    points = [GpxPoint(latitude=p.latitude, longitude=p.longitude, altitude=p.altitude) for p in course.points]
    waypoints = [GpxWayPoint(name=w.name, kind=w.kind, latitude=w.latitude, longitude=w.longitude) for w in course.waypoints]
    return GpxPayload(name=course.name, points=points, waypoints=waypoints)


@validate_call(validate_return=True)
def convert_gpx_into_course(gpx: GpxPayload, sport: Sport, sub_sport: SubSport, name: str, avg_speed: MetersPerSecond) -> CoursePayload:
    START_TIMESTAMP = datetime(2024, 1, 1, tzinfo=UTC)

    points = []

    cum_distance = 0.0
    total_ascent = 0.0
    total_descent = 0.0

    prev = None
    for i, p in enumerate(gpx.points):
        if prev is None:
            cum_distance = 0.0
            timestamp = START_TIMESTAMP
        else:
            seg = haversine_distance(prev.latitude, prev.longitude, p.latitude, p.longitude)
            cum_distance += seg
            timestamp = START_TIMESTAMP + timedelta(seconds=cum_distance / avg_speed)

            d_ele = p.altitude - prev.altitude
            if d_ele > 0:
                total_ascent += d_ele
            else:
                total_descent += -d_ele

        points.append(
            TrackPoint(
                latitude=p.latitude, longitude=p.longitude, cum_distance=cum_distance, altitude=p.altitude, timestamp=timestamp, speed=avg_speed
            )
        )
        prev = p

    total_time = cum_distance / avg_speed if avg_speed else 0.0

    # cumulative lap stats
    lap = Lap(
        time_range=TimeRange(start=START_TIMESTAMP, end=START_TIMESTAMP + timedelta(seconds=total_time)),
        total_timer_time=total_time,
        avg_speed=avg_speed,
        total_distance=cum_distance,
        total_ascent=total_ascent,
        total_descent=total_descent,
    )

    return CoursePayload(name=name, sport=sport, sub_sport=sub_sport, lap=lap, points=points, waypoints=[])
