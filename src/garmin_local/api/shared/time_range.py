from datetime import datetime, timedelta

from pydantic import BaseModel, model_validator


class TimeRange(BaseModel):
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def _check_range(self):
        if self.start > self.end:
            raise ValueError(f"start ({self.start}) must be before end ({self.end})")
        return self

    def intersection(self, other: "TimeRange") -> "TimeRange | None":
        start = max(self.start, other.start)
        end = min(self.end, other.end)
        if start >= end:
            return None
        return TimeRange(start=start, end=end)

    def overlaps(self, other: "TimeRange") -> bool:
        return max(self.start, other.start) < min(self.end, other.end)

    def duration(self) -> timedelta:
        return self.end - self.start

    def pretty_fmt(self) -> str:
        return f"{self.start} -> {self.end}"
