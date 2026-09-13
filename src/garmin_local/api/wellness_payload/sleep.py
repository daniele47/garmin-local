# WIP

from itertools import pairwise

from pydantic import BaseModel, Field, model_validator

from garmin_local.api.wellness_payload.values import AwakeningCount, FractionScore, Score, SleepLevel

from ..time_range import TimeRange


class SleepStats(BaseModel):
    average_stress_during_sleep: FractionScore
    awake_time_score: Score
    awakenings_count: AwakeningCount
    awakenings_count_score: Score
    combined_awake_score: Score
    deep_sleep_score: Score
    interruptions_score: Score
    light_sleep_score: Score
    overall_sleep_score: Score
    rem_sleep_score: Score
    sleep_duration_score: Score
    sleep_quality_score: Score
    sleep_recovery_score: Score
    sleep_restlessness_score: Score


class SleepLevels(BaseModel):
    time_range: TimeRange
    value: SleepLevel


class SleepPayload(BaseModel):
    levels: list[SleepLevels] = Field(min_length=1)
    stats: SleepStats | None = None

    @model_validator(mode="after")
    def _check_levels(self):
        # Levels must be contiguous
        for i, (prev, curr) in enumerate(pairwise(self.levels)):
            if prev.time_range.end != curr.time_range.start:
                raise ValueError(f"Gap between level {i} (ends {prev.time_range.end}) and level {i + 1} (starts {curr.time_range.start})")

        # Check no consecutive levels have same value
        for i, (prev_level, next_level) in enumerate(pairwise(self.levels)):
            if prev_level.value == next_level.value:
                raise ValueError(f"Same level type in consecutive ranges at index {i} ({prev_level.value}) and {i + 1} ({next_level.value})")

        return self

    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.levels[0].time_range.start,
            end=self.levels[-1].time_range.end,
        )
