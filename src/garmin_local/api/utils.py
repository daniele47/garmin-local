from pydantic import BaseModel, model_validator, ConfigDict
from datetime import datetime


class TimeRange(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    start: datetime
    end: datetime

    @model_validator(mode="after")
    def check_range(self):
        if self.start >= self.end:
            raise ValueError(f"start ({self.start}) must be before end ({self.end})")
        return self
