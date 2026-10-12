from datetime import datetime

from pydantic import BaseModel
from sortedcontainers_pydantic import SortedDict

from ..shared.time_range import TimeRange
from ..shared.values import HrvStatus, HrvValue


class HrvPayload(BaseModel):
    values: SortedDict[datetime, HrvValue] = SortedDict()
    status: HrvStatus | None = None

    def time_range(self) -> TimeRange | None:
        if len(self.values) == 0:
            return None
        return TimeRange(
            start=self.values.peekitem(0)[0],
            end=self.values.peekitem(-1)[0],
        )
