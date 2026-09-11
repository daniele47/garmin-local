from datetime import datetime, timedelta

from pydantic import BaseModel, ConfigDict, model_validator, validate_call


class TimeRange(BaseModel):
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def __check_range__(self):
        if self.start >= self.end:
            raise ValueError(f"start ({self.start}) must be before end ({self.end})")
        return self

    @validate_call(config=ConfigDict(defer_build=True), validate_return=True)
    def overlaps(self, other: "TimeRange") -> bool:
        return self.start < other.end and other.start < self.end

    @validate_call(config=ConfigDict(defer_build=True), validate_return=True)
    def duration(self) -> timedelta:
        return self.end - self.start
