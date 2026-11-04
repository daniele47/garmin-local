import logging
from itertools import pairwise

from pydantic import BaseModel, field_validator

from ..shared.time_range import TimeRange
from ..shared.values import Count, FractionalPercentage, Percentage, SleepLevel

_LOG = logging.getLogger(__name__)


class SleepStats(BaseModel):
    average_stress_during_sleep: FractionalPercentage | None = None
    awake_time_score: Percentage | None = None
    awakenings_count: Count | None = None
    awakenings_count_score: Percentage | None = None
    combined_awake_score: Percentage | None = None
    deep_sleep_score: Percentage | None = None
    interruptions_score: Percentage | None = None
    light_sleep_score: Percentage | None = None
    overall_sleep_score: Percentage | None = None
    rem_sleep_score: Percentage | None = None
    sleep_duration_score: Percentage | None = None
    sleep_quality_score: Percentage | None = None
    sleep_recovery_score: Percentage | None = None
    sleep_restlessness_score: Percentage | None = None


class SleepLevelRange(BaseModel):
    time_range: TimeRange
    value: SleepLevel


class SleepPayload(BaseModel):
    levels: list[SleepLevelRange] = []
    stats: SleepStats | None = None

    @field_validator("levels", mode="after")
    def _check_levels(cls, v):
        # Remove consecutive duplicates
        cleaned = [v[0]]
        for i, (prev, curr) in enumerate(pairwise(v)):
            if prev.value == curr.value:
                _LOG.warning("Collapsing consecutive entries (%s, %s) with same level", curr, prev)
                cleaned[-1].time_range.end = curr.time_range.end
            else:
                cleaned.append(curr)

        # Levels must be contiguous
        for i, (prev, curr) in enumerate(pairwise(cleaned)):
            if prev.time_range.end != curr.time_range.start:
                raise ValueError(f"Gap between level {i} (ends {prev.time_range.end}) and level {i + 1} (starts {curr.time_range.start})")

        # Check no consecutive levels have same value
        for i, (prev_level, next_level) in enumerate(pairwise(cleaned)):
            if prev_level.value == next_level.value:
                raise ValueError(f"Same level type in consecutive ranges at index {i} ({prev_level.value}) and {i + 1} ({next_level.value})")

        return cleaned

    def time_range(self) -> TimeRange | None:
        if len(self.levels) == 0:
            return None
        return TimeRange(
            start=self.levels[0].time_range.start,
            end=self.levels[-1].time_range.end,
        )
