from datetime import datetime

from pydantic import BaseModel
from sortedcontainers_pydantic import SortedDict

from ..shared.time_range import TimeRange
from ..shared.values import HrvStatus, HrvValue


class HrvStats(BaseModel):
    baseline_balanced_lower: HrvValue | None = None
    baseline_balanced_upper: HrvValue | None = None
    baseline_low_upper: HrvValue | None = None
    last_night_5_min_high: HrvValue | None = None
    last_night_average: HrvValue | None = None
    weekly_average: HrvValue | None = None
    status: HrvStatus | None = None


class HrvPayload(BaseModel):
    values: SortedDict[datetime, HrvValue] = SortedDict()
    stats: HrvStats = HrvStats()

    def time_range(self) -> TimeRange | None:
        if len(self.values) == 0:
            return None
        return TimeRange(
            start=self.values.peekitem(0)[0],
            end=self.values.peekitem(-1)[0],
        )
