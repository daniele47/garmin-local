from pydantic import model_validator
from datetime import datetime
from .base import ImmutableModel


class TimeRange(ImmutableModel):
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def check_range(self):
        if self.start >= self.end:
            raise ValueError(f"start ({self.start}) must be before end ({self.end})")
        return self
