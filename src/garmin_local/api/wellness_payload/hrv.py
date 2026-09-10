from pydantic import Field
from datetime import datetime
from sortedcontainers_pydantic import SortedDict
from ..base import ImmutableModel
from ..time_range import TimeRange


class HrvPayload(ImmutableModel):
    values: SortedDict[datetime, int] = Field(min_length=1)
    status: str | None = None

    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.values.peekitem(0)[0],
            end=self.values.peekitem(-1)[0],
        )
