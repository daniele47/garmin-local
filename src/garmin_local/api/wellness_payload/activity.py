from pydantic import BaseModel, NonNegativeFloat, NonNegativeInt, PositiveFloat, PositiveInt

from ..time_range import TimeRange
from .values import Sport


class SessionStats(BaseModel):
    # info
    sport: Sport
    time_range: TimeRange
    total_timer_time: PositiveFloat
    total_distance: NonNegativeFloat
    # averages
    avg_cadence: NonNegativeInt | None
    avg_heart_rate: PositiveInt | None
    avg_power: PositiveInt | None
    avg_running_cadence: NonNegativeInt | None
    avg_stance_time: NonNegativeFloat | None
    avg_step_length: NonNegativeFloat | None
    avg_temperature: int | None
    avg_vertical_oscillation: NonNegativeFloat | None
    avg_vertical_ratio: NonNegativeFloat | None
    avg_speed: NonNegativeFloat | None
    # max / min
    max_speed: NonNegativeFloat | None
    max_cadence: NonNegativeInt | None
    max_heart_rate: PositiveInt | None
    max_power: PositiveInt | None
    max_running_cadence: NonNegativeInt | None
    max_temperature: int | None
    min_temperature: int | None
    # totals
    total_anaerobic_training_effect: NonNegativeFloat | None
    total_ascent: NonNegativeInt | None
    total_calories: PositiveInt | None
    total_cycles: NonNegativeInt | None
    total_descent: NonNegativeInt | None
    total_strides: NonNegativeInt | None
    total_training_effect: NonNegativeFloat | None
    total_work: PositiveInt | None
    # others
    normalized_power: PositiveInt | None


class LapStats(BaseModel): ...


class ActivityPayload(BaseModel):
    time_range: TimeRange
