from pydantic import BaseModel, ConfigDict, model_validator
from typing import Literal
from ..utils import TimeRange


class SleepStats(BaseModel):
    average_stress_during_sleep: float
    awake_time_score: int
    awakenings_count: int
    awakenings_count_score: int
    combined_awake_score: int
    deep_sleep_score: int
    interruptions_score: int
    light_sleep_score: int
    overall_sleep_score: int
    rem_sleep_score: int
    sleep_duration_score: int
    sleep_quality_score: int
    sleep_recovery_score: int
    sleep_restlessness_score: int


class SleepLevel(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    time_range: TimeRange
    level: Literal["deep", "light", "rem", "awake"]


class SleepPayload(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    stats: SleepStats | None = None
    time_range: TimeRange
    levels: list[SleepLevel]

    @model_validator(mode="after")
    def check_levels_cover_range(self):
        if not self.levels:
            raise ValueError("SleepPayload must have at least one sleep level")

        # First level must start at payload start
        start_first_level = self.levels[0].time_range.start
        start_sleep = self.time_range.start
        if start_first_level != start_sleep:
            raise ValueError(f"First level starts at {start_first_level}, expected {start_sleep}")

        # Last level must end at payload end
        end_last_level = self.levels[-1].time_range.end
        end_sleep = self.time_range.end
        if end_last_level != end_sleep:
            raise ValueError(f"Last level ends at {end_last_level}, expected {end_sleep}")

        # Levels must be contiguous
        for i in range(len(self.levels) - 1):
            end_prev = self.levels[i].time_range.end
            start_new = self.levels[i + 1].time_range.start
            if end_prev != start_new:
                raise ValueError(f"Gap between level {i} (ends {end_prev}) and level {i + 1} (starts {start_new})")

        return self
