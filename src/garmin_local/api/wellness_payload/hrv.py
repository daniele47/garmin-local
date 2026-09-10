from pydantic import Field, BaseModel
from datetime import datetime
from sortedcontainers_pydantic import SortedDict
from ..time_range import TimeRange


class HrvPayload(BaseModel):
    values: SortedDict[datetime, int] = Field(min_length=1)
    status: str | None = None

    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.values.peekitem(0)[0],
            end=self.values.peekitem(-1)[0],
        )
