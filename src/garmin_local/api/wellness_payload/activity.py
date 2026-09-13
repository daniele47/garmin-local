from datetime import datetime, timedelta

from pydantic import BaseModel, Field

from ..time_range import TimeRange


class ActivityPayload(BaseModel):
    start_time: datetime
    total_time: timedelta = Field(gt=timedelta())
    # WIP

    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.start_time,
            end=self.start_time + self.total_time,
        )
