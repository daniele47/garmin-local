from pydantic import BaseModel, Field, NonNegativeFloat, NonNegativeInt, PositiveFloat, PositiveInt

from ..time_range import TimeRange
from .values import Sport


class SessionStats(BaseModel):
    # info
    sport: Sport
    time_range: TimeRange
    total_timer_time: PositiveFloat
    total_distance: NonNegativeFloat
    # averages
    avg_cadence: NonNegativeInt | None = None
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
    max_cadence: NonNegativeInt | None = None
    max_heart_rate: PositiveInt | None = None
    max_power: PositiveInt | None = None
    max_running_cadence: NonNegativeInt | None = None
    max_temperature: int | None = None
    min_temperature: int | None = None
    # totals
    total_anaerobic_training_effect: NonNegativeFloat | None = None
    total_ascent: NonNegativeInt | None = None
    total_calories: PositiveInt | None = None
    total_cycles: NonNegativeInt | None = None
    total_descent: NonNegativeInt | None = None
    total_strides: NonNegativeInt | None = None
    total_training_effect: NonNegativeFloat | None = None
    total_work: PositiveInt | None = None
    # others
    normalized_power: PositiveInt | None = None


class LapStats(BaseModel): ...


class ActivityPayload(BaseModel):
    sessions_stats: list[SessionStats] = Field(min_length=1)
