from itertools import pairwise

from pydantic import BaseModel, field_validator

from .hrv import HrvPayload
from .monitoring import MonitoringPayload
from .sleep import SleepPayload


class WellnessPayload(BaseModel):
    sleep: list[SleepPayload] = []
    hrv: list[HrvPayload] = []
    monitoring: MonitoringPayload = MonitoringPayload()

    @field_validator("sleep", "hrv", mode="after")
    def __sort_and_check__(cls, v):
        v.sort(key=lambda item: item.time_range().start)

        # deduplicate consecutive identical items
        deduped = []
        for item in v:
            if deduped and item == deduped[-1]:
                continue
            deduped.append(item)

        # check no overlaps
        for prev, curr in pairwise(deduped):
            if prev.time_range().overlaps(curr.time_range()):
                raise ValueError(f"overlap: {prev.time_range()} and {curr.time_range()}")

        return deduped
