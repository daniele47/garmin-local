import itertools
import logging
from datetime import UTC, datetime, timedelta
from math import cos, radians, sqrt

from gpxpy.geo import haversine_distance
from pydantic import validate_call

from ..api.fit.course import CoursePayload, Lap, TrackPoint, TrackWaypoint
from ..api.gpx import GpxPayload, GpxPoint, GpxWayPoint
from ..api.shared.time_range import TimeRange
from ..api.shared.values import MetersPerSecond, Sport, SubSport

_LOG = logging.getLogger(__name__)


@validate_call(validate_return=True)
def convert_course_into_gpx(course: CoursePayload) -> GpxPayload:
    points = [GpxPoint(latitude=p.latitude, longitude=p.longitude, altitude=p.altitude) for p in course.points]
    waypoints = [GpxWayPoint(name=w.name, kind=str(w.kind), latitude=w.latitude, longitude=w.longitude) for w in course.waypoints]
    return GpxPayload(name=course.name, points=points, waypoints=waypoints)


def _project_waypoint_on_segment(waypoint_lat, waypoint_lon, a, b, radius=6371000.0):
    lat0 = radians(waypoint_lat)
    cos_lat0 = cos(lat0)
    ax = radians(a.longitude - waypoint_lon) * cos_lat0 * radius
    ay = radians(a.latitude - waypoint_lat) * radius
    bx = radians(b.longitude - waypoint_lon) * cos_lat0 * radius
    by = radians(b.latitude - waypoint_lat) * radius
    dx = bx - ax
    dy = by - ay
    if dx == 0 and dy == 0:
        return 0.0, sqrt(ax * ax + ay * ay)
    t = -(ax * dx + ay * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    qx = ax + t * dx
    qy = ay + t * dy
    return t, sqrt(qx * qx + qy * qy)


def _interpolate(a_lat, a_lon, b_lat, b_lon, t):
    return a_lat + t * (b_lat - a_lat), a_lon + t * (b_lon - a_lon)


@validate_call(validate_return=True)
def convert_gpx_into_course(gpx: GpxPayload, sport: Sport, sub_sport: SubSport, name: str, avg_speed: MetersPerSecond) -> CoursePayload:
    START_TIMESTAMP = datetime(2024, 1, 1, tzinfo=UTC)

    points = []
    cum_distances = []

    cum_distance = 0.0
    total_ascent = 0.0
    total_descent = 0.0

    prev = None
    for p in gpx.points:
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
        cum_distances.append(cum_distance)
        prev = p

    waypoints = []
    for wp in gpx.waypoints:
        best = None

        for i in range(len(gpx.points) - 1):
            a = gpx.points[i]
            b = gpx.points[i + 1]
            t, dist_m = _project_waypoint_on_segment(wp.latitude, wp.longitude, a, b)

            if best is None or dist_m < best[0]:
                snapped_lat, snapped_lon = _interpolate(a.latitude, a.longitude, b.latitude, b.longitude, t)
                seg_len = cum_distances[i + 1] - cum_distances[i]
                wp_cum = cum_distances[i] + t * seg_len
                best = (dist_m, snapped_lat, snapped_lon, wp_cum)

        assert best is not None
        dist_m, snapped_lat, snapped_lon, wp_cum = best

        if dist_m > 1000.0:
            _LOG.warning("Waypoint %r moved %.0fm to reach the path", wp.name, dist_m)
        try:
            kind = int(wp.kind)
        except ValueError:
            kind = wp.kind
        waypoints.append(TrackWaypoint(latitude=snapped_lat, longitude=snapped_lon, cum_distance=wp_cum, name=wp.name, kind=kind))

    waypoints.sort(key=lambda w: w.cum_distance)
    for prev_wp, curr_wp in itertools.pairwise(waypoints):
        if curr_wp.cum_distance - prev_wp.cum_distance < 100.0:
            _LOG.warning("Waypoints %r and %r are %.0fm apart on the course", prev_wp.name, curr_wp.name, curr_wp.cum_distance - prev_wp.cum_distance)

    total_time = cum_distance / avg_speed if avg_speed else 0.0

    lap = Lap(
        time_range=TimeRange(start=START_TIMESTAMP, end=START_TIMESTAMP + timedelta(seconds=total_time)),
        total_timer_time=total_time,
        avg_speed=avg_speed,
        total_distance=cum_distance,
        total_ascent=total_ascent,
        total_descent=total_descent,
    )

    return CoursePayload(name=name, sport=sport, sub_sport=sub_sport, lap=lap, points=points, waypoints=waypoints)
