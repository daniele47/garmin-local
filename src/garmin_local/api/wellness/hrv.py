from datetime import datetime

from pydantic import BaseModel, Field
from sortedcontainers_pydantic import SortedDict

from ..shared.time_range import TimeRange
from ..shared.values import HrvStatus, HrvValue


class HrvPayload(BaseModel):
    values: SortedDict[datetime, HrvValue] = Field(min_length=1)
    status: HrvStatus | None = None

    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.values.peekitem(0)[0],
            end=self.values.peekitem(-1)[0],
        )
