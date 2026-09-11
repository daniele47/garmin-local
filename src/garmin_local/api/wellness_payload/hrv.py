from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, validate_call
from sortedcontainers_pydantic import SortedDict

from ..time_range import TimeRange

HrvValue = Annotated[int, Field(ge=0, le=500)]


class HrvPayload(BaseModel):
    values: SortedDict[datetime, HrvValue] = Field(min_length=1)
    status: str | None = None

    @validate_call(validate_return=True)
    def time_range(self) -> TimeRange:
        return TimeRange(
            start=self.values.peekitem(0)[0],
            end=self.values.peekitem(-1)[0],
        )
