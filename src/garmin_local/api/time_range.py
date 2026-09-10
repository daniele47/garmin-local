from pydantic import model_validator, BaseModel
from datetime import datetime


class TimeRange(BaseModel):
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def check_range(self):
        if self.start >= self.end:
            raise ValueError(f"start ({self.start}) must be before end ({self.end})")
        return self
