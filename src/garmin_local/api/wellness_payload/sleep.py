from typing import Literal

from pydantic import BaseModel, Field, model_validator, validate_call

from ..time_range import TimeRange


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
    time_range: TimeRange
    value: Literal["deep", "light", "rem", "awake"]


class SleepPayload(BaseModel):
    levels: list[SleepLevel] = Field(min_length=1)
    stats: SleepStats | None = None

    @model_validator(mode="after")
    def check_levels(self):
        # Levels must be contiguous
        for i in range(len(self.levels) - 1):
            end_prev = self.levels[i].time_range.end
            start_new = self.levels[i + 1].time_range.start
            if end_prev != start_new:
                raise ValueError(f"Gap between level {i} (ends {end_prev}) and level {i + 1} (starts {start_new})")

        # Check no consecutive levels have same value
        for i in range(1, len(self.levels)):
            prev_level = self.levels[i - 1].value
            next_level = self.levels[i].value
            if prev_level == next_level:
                raise ValueError(f"Same level type in consecutive ranges at index {i - 1} ({prev_level}) and {i} ({next_level})")

        return self

    @validate_call(validate_return=True)
    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.levels[0].time_range.start,
            end=self.levels[-1].time_range.end,
        )
