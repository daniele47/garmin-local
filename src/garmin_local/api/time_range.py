from pydantic import model_validator, BaseModel, validate_call
from datetime import datetime


class TimeRange(BaseModel):
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def check_range(self):
        if self.start >= self.end:
            raise ValueError(f"start ({self.start}) must be before end ({self.end})")
        return self

    @validate_call(validate_return=True)
    def overlaps(self, other: "TimeRange") -> bool:
        return self.start < other.end and other.start < self.end
