from datetime import datetime, timedelta

from pydantic import BaseModel, model_validator


class TimeRange(BaseModel):
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def __check_range__(self):
        if self.start >= self.end:
            raise ValueError(f"start ({self.start}) must be before end ({self.end})")
        return self

    def overlaps(self, other: "TimeRange") -> bool:
        return self.start < other.end and other.start < self.end

    def duration(self) -> timedelta:
        return self.end - self.start
