from pydantic import BaseModel, Field

from ..time_range import TimeRange
from .values import (
    Celsius,
    ElevationMeters,
    FractionalPercentage,
    HeartRateValue,
    Joules,
    KiloCalorie,
    Meters,
    MetersPerSecond,
    MilliMeters,
    MilliSeconds,
    Seconds,
    Sport,
    TrainingScore,
    Watts,
)


class SplitStats(BaseModel):
    # info
    time_range: TimeRange
    total_timer_time: Seconds
    total_distance: Meters

    # averages
    # avg_cadence: NonNegativeFloat | None = None
    avg_heart_rate: HeartRateValue | None = None
    avg_power: Watts | None = None
    # avg_running_cadence: NonNegativeInt | None = None
    avg_stance_time: MilliSeconds | None = None
    avg_step_length: MilliMeters | None = None
    avg_temperature: Celsius | None = None
    avg_vertical_oscillation: MilliMeters | None = None
    avg_vertical_ratio: FractionalPercentage | None = None
    avg_speed: MetersPerSecond | None = None

    # max / min
    max_speed: MetersPerSecond | None = None
    # max_cadence: NonNegativeFloat | None = None
    max_heart_rate: HeartRateValue | None = None
    max_power: Watts | None = None
    # max_running_cadence: NonNegativeInt | None = None
    max_temperature: Celsius | None = None
    min_temperature: Celsius | None = None
    max_altitude: ElevationMeters | None = None
    min_altitude: ElevationMeters | None = None

    # totals
    total_ascent: Meters | None = None
    total_calories: KiloCalorie | None = None
    # total_cycles: NonNegativeInt | None = None
    total_descent: Meters | None = None
    # total_strides: NonNegativeInt | None = None
    total_work: Joules | None = None
    normalized_power: Watts | None = None


class SessionStats(SplitStats):
    sport: Sport
    total_anaerobic_training_effect: TrainingScore | None = None
    total_aerobic_training_effect: TrainingScore | None = None


class LapStats(SplitStats): ...


class ActivityPayload(BaseModel):
    sessions_stats: list[SessionStats] = Field(min_length=1)
    laps_stats: list[LapStats] = []

    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.sessions_stats[0].time_range.start,
            end=self.sessions_stats[-1].time_range.end,
        )
