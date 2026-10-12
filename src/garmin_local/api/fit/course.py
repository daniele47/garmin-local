from datetime import datetime

from pydantic import BaseModel

from ..shared.time_range import TimeRange
from ..shared.values import AltitudeMeters, Latitude, Longitude, Meters, MetersPerSecond, Seconds, Sport, SubSport, WaypointKind


class Lap(BaseModel):
    time_range: TimeRange
    total_timer_time: Seconds
    avg_speed: MetersPerSecond
    total_distance: Meters
    total_ascent: AltitudeMeters
    total_descent: AltitudeMeters


class TrackPoint(BaseModel):
    latitude: Latitude
    longitude: Longitude
    cum_distance: Meters
    altitude: AltitudeMeters
    timestamp: datetime
    speed: MetersPerSecond


class TrackWaypoint(BaseModel):
    latitude: Latitude
    longitude: Longitude
    cum_distance: Meters
    name: str
    kind: WaypointKind


class CoursePayload(BaseModel):
    name: str
    sport: Sport
    sub_sport: SubSport = "generic"
    lap: Lap
    points: list[TrackPoint] = []
    waypoints: list[TrackWaypoint] = []
