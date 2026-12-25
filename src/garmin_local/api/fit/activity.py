import logging
from datetime import datetime, timedelta
from itertools import chain, pairwise

from pydantic import BaseModel, Field, field_validator, model_validator
from sortedcontainers_pydantic import SortedDict

from ...utils.compute import compute_coords_distance, coords_into_svg_breadcumb
from ..shared.time_range import TimeRange
from ..shared.values import *

_LOG = logging.getLogger(__name__)


class ActivityExtras(BaseModel):
    name: str | None = None
    city: str | None = None
    admin1: str | None = None
    admin2: str | None = None
    admin3: str | None = None
    country: str | None = None
    svg_breadcumbs: str | None = None


class TimeInZone(BaseModel):
    upper_bound: HeartRateValue | Watts
    time_in_zone: Seconds


class Segment(BaseModel):
    # time
    time_range: TimeRange
    total_time: Seconds | None = None
    total_timer_time: Seconds | None = None
    total_moving_time: Seconds | None = None
    # speed
    avg_speed: MetersPerSecond | None = None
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
    extras: ActivityExtras = ActivityExtras()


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
    extras: ActivityExtras = ActivityExtras()

    @field_validator("sessions", "laps", "splits", "pauses", mode="after")
    def _check_time_ranges(cls, v):
        # Levels must be contiguous
        for i, (prev, curr) in enumerate(pairwise(v)):
            overlap = prev.time_range.end - curr.time_range.start
            if overlap > timedelta() and overlap <= timedelta(seconds=3):
                _LOG.warning(f"Overlap found between item {i}({prev.time_range.end}) and {i + 1}({curr.time_range.start}): {overlap}")
            elif overlap > timedelta(seconds=3):
                raise ValueError(f"Overlap between item {i}({prev.time_range.end}) and {i + 1}({curr.time_range.start}): : {overlap}")

        return v

    @model_validator(mode="after")
    def _check_items_fit_activity_time_range(self):
        activity_range = self.time_range()

        # assert elapsed_time >= timer_timer >= moving time
        for segment in chain(self.sessions, self.laps):
            elapsed_time = segment.time_range.duration().total_seconds()
            timer_time = segment.total_timer_time
            moving_time = segment.total_moving_time
            if segment.total_time is not None and segment.total_time != segment.time_range.duration().total_seconds():
                raise ValueError(f"total time ({segment.total_time}) doesn't match time range ({segment.time_range})!")
            if timer_time is not None:
                if timer_time < 0:
                    raise ValueError(f"timer time ({timer_time}) cannot be negative")
                if elapsed_time < timer_time:
                    raise ValueError(f"elapsed time ({elapsed_time}) smaller then timer time ({timer_time})")
            if moving_time is not None:
                if moving_time < 0:
                    raise ValueError(f"moving time ({moving_time}) cannot be negative")
                if elapsed_time < moving_time:
                    raise ValueError(f"elapsed time ({elapsed_time}) smaller then moving time ({moving_time})")
            if None not in (timer_time, moving_time) and timer_time < moving_time:
                raise ValueError(f"timer time ({timer_time}) smaller then moving time ({moving_time})")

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

    def derive_missing(self, derive_extras: bool = True) -> ActivityPayload:
        # derive on points
        points = self.points
        for (prev_timestamp, prev), (timestamp, curr) in pairwise(points.items()):
            # distance
            if curr.distance is None:
                if None in (prev.latitude, prev.longitude, curr.latitude, curr.longitude):
                    continue
                curr.distance = compute_coords_distance(prev.latitude, prev.longitude, curr.latitude, curr.longitude)
            # speed
            min_allowed_timedelta = 0.5
            if curr.speed is None and curr.distance is not None:
                elapsed = (timestamp - prev_timestamp).total_seconds()
                assert elapsed > 0
                if elapsed >= min_allowed_timedelta:
                    curr.speed = curr.distance / elapsed

        # derive on segments
        for session in self.sessions:
            _derive_segment(session, self.points, self.pauses)
        for lap in self.laps:
            _derive_segment(lap, self.points, self.pauses)

        # derive extras
        if derive_extras:
            self.derive_extras()

        # validate for excess of caution
        return ActivityPayload.model_validate(self)

    def compute_segment_stats(self, time_range: TimeRange) -> Segment:
        return _derive_segment(Segment(time_range=time_range), self.points, self.pauses)

    def derive_extras(self, cache: tuple[list[tuple], list[dict]] | None = None):
        _derive_extras(self.extras, self.points, self.time_range(), sorted({s.sport for s in self.sessions}), cache=cache)
        for session in self.sessions:
            _derive_extras(session.extras, self.points, session.time_range, [session.sport], cache=cache)

    def get_sessions_first_coords(self) -> list[tuple]:
        return [
            coords
            for time_range in [self.time_range(), *(s.time_range for s in self.sessions)]
            if (coords := _get_first_valid_coords(self.points, time_range)) is not None
        ]


def _get_first_valid_coords(points: SortedDict[datetime, TrackPoint], time_range: TimeRange) -> tuple | None:
    for time in points.irange(time_range.start, time_range.end):
        point = points[time]
        if point.latitude is not None and point.longitude is not None:
            return point.latitude, point.longitude
    return None


def _derive_extras(extras: ActivityExtras, points: SortedDict[datetime, TrackPoint], time_range: TimeRange, sports: list[str], cache=None):
    if extras.name is None:
        from ...cli.utils import query_reverse_geocoder

        coords = _get_first_valid_coords(points, time_range)
        geoncode = None if coords is None else query_reverse_geocoder([coords], cache)
        name = "-".join(sorted(sports))
        if geoncode:
            extras.city = geoncode[0]["name"]
            extras.admin1 = geoncode[0].get("admin1")
            extras.admin2 = geoncode[0].get("admin2")
            extras.admin3 = geoncode[0].get("admin3")
            extras.country = geoncode[0]["cc"]
            name = f"{geoncode[0]['name']} {name}"
        extras.name = name
    if extras.svg_breadcumbs is None:
        act_coords = []
        for time in points.irange(time_range.start, time_range.end):
            point = points[time]
            if point.latitude is not None and point.longitude is not None:
                act_coords.append([point.longitude, point.latitude])
        if act_coords:
            extras.svg_breadcumbs = coords_into_svg_breadcumb(act_coords)


def _derive_segment(segment: Segment, points: SortedDict[datetime, TrackPoint], pauses: list[Pause]) -> Segment:
    # distance/speed
    tot_distance = None
    max_speed = None

    # totals
    tot_cadence = None
    tot_heart_rate = None
    tot_power = None
    tot_stance_time = None
    tot_step_length = None
    tot_temperature = None
    tot_vertical_oscillation = None
    tot_vertical_ratio = None

    # counts for avg
    count_cadence = 0
    count_heart_rate = 0
    count_power = 0
    count_stance_time = 0
    count_step_length = 0
    count_temperature = 0
    count_vertical_oscillation = 0
    count_vertical_ratio = 0

    # max / min
    max_cadence = None
    max_heart_rate = None
    max_power = None
    max_temperature = None
    min_temperature = None
    max_altitude = None
    min_altitude = None

    # (1st pass) iterate all points in segment
    for timestamp in points.irange(
        minimum=segment.time_range.start,
        maximum=segment.time_range.end,
        inclusive=(True, True),
    ):
        point = points[timestamp]

        if point.distance is not None:
            tot_distance = (tot_distance or 0.0) + point.distance
        if point.speed is not None:
            max_speed = max(max_speed, point.speed) if max_speed is not None else point.speed
        if point.cadence is not None:
            count_cadence += 1
            tot_cadence = (tot_cadence or 0.0) + point.cadence
            max_cadence = max(max_cadence, point.cadence) if max_cadence is not None else point.cadence
        if point.heart_rate is not None:
            count_heart_rate += 1
            tot_heart_rate = (tot_heart_rate or 0.0) + point.heart_rate
            max_heart_rate = max(max_heart_rate, point.heart_rate) if max_heart_rate is not None else point.heart_rate
        if point.power is not None:
            count_power += 1
            tot_power = (tot_power or 0.0) + point.power
            max_power = max(max_power, point.power) if max_power is not None else point.power
        if point.stance_time is not None:
            count_stance_time += 1
            tot_stance_time = (tot_stance_time or 0.0) + point.stance_time
        if point.step_length is not None:
            count_step_length += 1
            tot_step_length = (tot_step_length or 0.0) + point.step_length
        if point.temperature is not None:
            count_temperature += 1
            tot_temperature = (tot_temperature or 0.0) + point.temperature
            max_temperature = max(max_temperature, point.temperature) if max_temperature is not None else point.temperature
            min_temperature = min(min_temperature, point.temperature) if min_temperature is not None else point.temperature
        if point.vertical_oscillation is not None:
            count_vertical_oscillation += 1
            tot_vertical_oscillation = (tot_vertical_oscillation or 0.0) + point.vertical_oscillation
        if point.vertical_ratio is not None:
            count_vertical_ratio += 1
            tot_vertical_ratio = (tot_vertical_ratio or 0.0) + point.vertical_ratio
        if point.altitude is not None:
            max_altitude = max(max_altitude, point.altitude) if max_altitude is not None else point.altitude
            min_altitude = min(min_altitude, point.altitude) if min_altitude is not None else point.altitude

    # assign missing values
    if segment.total_distance is None:
        segment.total_distance = tot_distance
    if segment.max_speed is None:
        segment.max_speed = max_speed

    # averages
    if segment.avg_cadence is None and tot_cadence is not None and count_cadence > 0:
        segment.avg_cadence = tot_cadence / float(count_cadence)
    if segment.avg_heart_rate is None and tot_heart_rate is not None and count_heart_rate > 0:
        segment.avg_heart_rate = tot_heart_rate / float(count_heart_rate)
    if segment.avg_power is None and tot_power is not None and count_power > 0:
        segment.avg_power = tot_power / float(count_power)
    if segment.avg_stance_time is None and tot_stance_time is not None and count_stance_time > 0:
        segment.avg_stance_time = tot_stance_time / float(count_stance_time)
    if segment.avg_step_length is None and tot_step_length is not None and count_step_length > 0:
        segment.avg_step_length = tot_step_length / float(count_step_length)
    if segment.avg_temperature is None and tot_temperature is not None and count_temperature > 0:
        segment.avg_temperature = tot_temperature / float(count_temperature)
    if segment.avg_vertical_oscillation is None and tot_vertical_oscillation is not None and count_vertical_oscillation > 0:
        segment.avg_vertical_oscillation = tot_vertical_oscillation / float(count_vertical_oscillation)
    if segment.avg_vertical_ratio is None and tot_vertical_ratio is not None and count_vertical_ratio > 0:
        segment.avg_vertical_ratio = tot_vertical_ratio / float(count_vertical_ratio)

    # max / min
    if segment.max_cadence is None:
        segment.max_cadence = max_cadence
    if segment.max_heart_rate is None:
        segment.max_heart_rate = max_heart_rate
    if segment.max_power is None:
        segment.max_power = max_power
    if segment.max_temperature is None:
        segment.max_temperature = max_temperature
    if segment.min_temperature is None:
        segment.min_temperature = min_temperature
    if segment.max_altitude is None:
        segment.max_altitude = max_altitude
    if segment.min_altitude is None:
        segment.min_altitude = min_altitude

    # totals
    if segment.total_work is None:
        segment.total_work = tot_power

    # (2nd pass) timer time and speed
    if segment.total_time is None:
        segment.total_time = segment.time_range.duration().total_seconds()
    if segment.avg_speed is None and segment.total_distance is not None and segment.total_time > 0:
        segment.avg_speed = segment.total_distance / segment.total_time
    if segment.total_timer_time is None:
        overlapping_pauses = (overlap.duration() for pause in pauses if (overlap := segment.time_range.intersection(pause.time_range)) is not None)
        paused_time = sum(overlapping_pauses, timedelta())
        segment.total_timer_time = (segment.time_range.duration() - paused_time).seconds
    if segment.avg_timer_speed is None and segment.total_distance is not None and segment.total_timer_time > 0:
        segment.avg_timer_speed = segment.total_distance / segment.total_timer_time

    # (3rd pass) iterate all consecutive pairs
    total_ascent = None
    total_descent = None
    total_moving_time = 0.0
    max_gap = timedelta(seconds=10)
    pause_index = 0

    for prev_time, timestamp in pairwise(
        points.irange(
            minimum=segment.time_range.start,
            maximum=segment.time_range.end,
            inclusive=(True, True),
        )
    ):
        prev_point = points[prev_time]
        curr_point = points[timestamp]

        # total ascent/descent
        if None not in (prev_point.altitude, curr_point.altitude):
            if total_ascent is None:
                total_ascent = 0.0
            if total_descent is None:
                total_descent = 0.0
            delta_alt = curr_point.altitude - prev_point.altitude
            if delta_alt > 0:
                total_ascent += delta_alt
            elif delta_alt < 0:
                total_descent -= delta_alt

        # total still time
        tr = TimeRange(start=prev_time, end=timestamp)
        if prev_point.speed and curr_point.speed and tr.duration() <= max_gap:
            while pause_index < len(pauses) and pauses[pause_index].time_range.end <= tr.start:
                pause_index += 1
            paused_time = timedelta()
            if pause_index < len(pauses):
                pause = pauses[pause_index]
                if (overlap := tr.intersection(pause.time_range)) is not None:
                    paused_time = overlap.duration()
            total_moving_time += tr.duration().total_seconds() - paused_time.total_seconds()

    # add computations to segment
    if segment.total_ascent is None:
        segment.total_ascent = total_ascent
    if segment.total_descent is None:
        segment.total_descent = total_descent
    if segment.total_moving_time is None:
        segment.total_moving_time = total_moving_time
    if segment.avg_moving_speed is None and segment.total_distance is not None and segment.total_moving_time > 0:
        segment.avg_moving_speed = segment.total_distance / segment.total_moving_time

    return segment
