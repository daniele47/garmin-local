from pydantic import BaseModel
from datetime import datetime
from typing import Literal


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
    start: datetime
    end: datetime
    level: Literal["deep", "light", "rem", "awake"]


class SleepPayload(BaseModel):
    stats: SleepStats | None = None
    start: datetime
    end: datetime
    levels: list[SleepLevel]
