from datetime import datetime

from pydantic import BaseModel, Field, validate_call
from sortedcontainers_pydantic import SortedDict

from ..time_range import TimeRange


class HrvPayload(BaseModel):
    values: SortedDict[datetime, int] = Field(min_length=1)
    status: str | None = None

    @validate_call(validate_return=True)
    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.values.peekitem(0)[0],
            end=self.values.peekitem(-1)[0],
        )
