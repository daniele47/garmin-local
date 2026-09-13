from pydantic import BaseModel

from ..time_range import TimeRange


class ActivityPayload(BaseModel):
    time_range: TimeRange
