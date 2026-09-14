from pydantic import BaseModel, Field, NonNegativeFloat, NonNegativeInt, PositiveFloat, PositiveInt

from ..time_range import TimeRange
from .values import Sport


class SplitStats(BaseModel):
    # info
    time_range: TimeRange
    total_timer_time: PositiveFloat
    total_distance: NonNegativeFloat
    # averages
    avg_cadence: NonNegativeFloat | None = None
    avg_heart_rate: PositiveInt | None = None
    avg_power: PositiveInt | None = None
    avg_running_cadence: NonNegativeInt | None = None
    avg_stance_time: NonNegativeFloat | None = None
    avg_step_length: NonNegativeFloat | None = None
    avg_temperature: int | None = None
    avg_vertical_oscillation: NonNegativeFloat | None = None
    avg_vertical_ratio: NonNegativeFloat | None = None
    avg_speed: NonNegativeFloat | None = None
    # max / min
    max_speed: NonNegativeFloat | None = None
    max_cadence: NonNegativeFloat | None = None
    max_heart_rate: PositiveInt | None = None
    max_power: PositiveInt | None = None
    max_running_cadence: NonNegativeInt | None = None
    max_temperature: int | None = None
    min_temperature: int | None = None
    # totals
    total_ascent: NonNegativeInt | None = None
    total_calories: PositiveInt | None = None
    total_cycles: NonNegativeInt | None = None
    total_descent: NonNegativeInt | None = None
    total_strides: NonNegativeInt | None = None
    total_work: PositiveInt | None = None
    # others
    normalized_power: PositiveInt | None = None


class SessionStats(SplitStats):
    sport: Sport
    total_anaerobic_training_effect: NonNegativeFloat | None = None
    total_aerobic_training_effect: NonNegativeFloat | None = None


class LapStats(SplitStats): ...


class ActivityPayload(BaseModel):
    sessions_stats: list[SessionStats] = Field(min_length=1)
    laps_stats: list[LapStats] = []

    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.sessions_stats[0].time_range.start,
            end=self.sessions_stats[-1].time_range.end,
        )

    # TODO:
    #   - derive total distance, time_range, ...
    #   - add checks, where possible. (only on times and distance)
