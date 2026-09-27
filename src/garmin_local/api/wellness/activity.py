from datetime import datetime
from itertools import pairwise

from pydantic import BaseModel, Field, field_validator, model_validator, validate_call
from sortedcontainers_pydantic import SortedDict

from ...utils.compute import compute_coords_distance
from ..shared.time_range import TimeRange
from ..shared.values import *


class TimeInZone(BaseModel):
    upper_bound: HeartRateValue | Watts
    time_in_zone: Seconds


class Segment(BaseModel):
    # time
    time_range: TimeRange
    total_timer_time: Seconds | None = None
    total_moving_time: Seconds | None = None
    # speed
    avg_timer_speed: MetersPerSecond | None = None
    avg_moving_speed: MetersPerSecond | None = None
    max_speed: MetersPerSecond | None = None
    # distance
    total_distance: Meters | None = None

    # averages
    avg_cadence: CyclesPerMinute | None = None
    avg_heart_rate: HeartRateValue | None = None
    avg_power: Watts | None = None
    avg_stance_time: MilliSeconds | None = None
    avg_step_length: MilliMeters | None = None
    avg_temperature: Celsius | None = None
    avg_vertical_oscillation: MilliMeters | None = None
    avg_vertical_ratio: FractionalPercentage | None = None

    # max / min
    max_cadence: CyclesPerMinute | None = None
    max_heart_rate: HeartRateValue | None = None
    max_power: Watts | None = None
    max_temperature: Celsius | None = None
    min_temperature: Celsius | None = None
    max_altitude: AltitudeMeters | None = None
    min_altitude: AltitudeMeters | None = None

    # totals
    total_ascent: Meters | None = None
    total_calories: KiloCalorie | None = None
    total_cycles: Cycles | None = None
    total_descent: Meters | None = None
    total_work: Joules | None = None
    normalized_power: Watts | None = None

    # time in zones
    time_in_zone_heart_rate: list[TimeInZone] = []
    time_in_zone_power: list[TimeInZone] = []


class Session(Segment):
    sport: Sport
    total_anaerobic_training_effect: TrainingScore | None = None
    total_aerobic_training_effect: TrainingScore | None = None


class Lap(Segment): ...


class Split(BaseModel):
    time_range: TimeRange
    kind: SplitKind


class TrackPoint(BaseModel):
    # location
    distance: Meters | None = None
    altitude: AltitudeMeters | None = None
    latitude: Latitude | None = None
    longitude: Longitude | None = None
    speed: MetersPerSecond | None = None

    # sensors data
    cadence: CyclesPerMinute | None = None
    heart_rate: HeartRateValue | None = None
    power: Watts | None = None
    stance_time: MilliSeconds | None = None
    step_length: MilliMeters | None = None
    temperature: Celsius | None = None
    vertical_oscillation: MilliMeters | None = None
    vertical_ratio: FractionalPercentage | None = None


class Pause(BaseModel):
    time_range: TimeRange


class ActivityPayload(BaseModel):
    sessions: list[Session] = Field(min_length=1)
    laps: list[Lap] = []
    splits: list[Split] = []
    splits_stats: dict[SplitKind, Seconds] = {}
    pauses: list[Pause] = []
    points: SortedDict[datetime, TrackPoint] = SortedDict()

    @field_validator("sessions", "laps", "splits", "pauses", mode="after")
    def _check_time_ranges(cls, v):
        # Levels must be contiguous
        for i, (prev, curr) in enumerate(pairwise(v)):
            if prev.time_range.end > curr.time_range.start:
                raise ValueError(f"Overlap between item {i}({prev.time_range.end}) and {i + 1}({curr.time_range.start})")

        return v

    @model_validator(mode="after")
    def _check_items_fit_activity_time_range(self):
        activity_range = self.time_range()

        for name, items in (
            ("split", self.splits),
            ("pause", self.pauses),
            ("laps", self.laps),
        ):
            for i, item in enumerate(items):
                if item.time_range.start < activity_range.start or item.time_range.end > activity_range.end:
                    raise ValueError(
                        f"{name} {i} ({item.time_range.start} - {item.time_range.end}) "
                        f"does not fit within activity time range "
                        f"({activity_range.start} - {activity_range.end})"
                    )

        for timestamp in self.points:
            if timestamp < activity_range.start or timestamp > activity_range.end:
                raise ValueError(f"Point at {timestamp} does not fit within activity time range ({activity_range.start} - {activity_range.end})")

        return self

    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.sessions[0].time_range.start,
            end=self.sessions[-1].time_range.end,
        )


def derive_segment(segment: Segment, points: SortedDict[datetime, TrackPoint], pauses: list[Pause]):
    total_distance = None
    max_speed = None

    # iterate all points in segment
    for timestamp in points.irange(
        minimum=segment.time_range.start,
        maximum=segment.time_range.end,
        inclusive=(True, True),
    ):
        point = points[timestamp]

        if point.distance is not None:
            total_distance = (total_distance or 0.0) + point.distance
        if point.speed is not None:
            max_speed = max(max_speed or 0.0, point.speed)

    # assign missing values
    if segment.total_distance is None:
        segment.total_distance = total_distance
    if segment.max_speed is None:
        segment.max_speed = max_speed


@validate_call(validate_return=True)
def derive_missing(activity: ActivityPayload) -> ActivityPayload:

    # derive on points
    points = activity.points
    for (prev_timestamp, prev), (timestamp, curr) in pairwise(points.items()):
        # distance
        if curr.distance is None:
            if None in (prev.latitude, prev.longitude, curr.latitude, curr.longitude):
                continue
            curr.distance = compute_coords_distance(prev.latitude, prev.longitude, curr.latitude, curr.longitude)
        # speed
        if curr.speed is None and curr.distance is not None:
            elapsed = (timestamp - prev_timestamp).total_seconds()
            assert elapsed >= 0
            if elapsed > 0:
                curr.speed = curr.distance / elapsed

    # derive on segments
    for session in activity.sessions:
        derive_segment(session, activity.points, activity.pauses)
    for lap in activity.laps:
        derive_segment(lap, activity.points, activity.pauses)

    return activity
