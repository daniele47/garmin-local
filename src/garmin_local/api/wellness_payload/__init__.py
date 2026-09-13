from itertools import groupby, pairwise

from pydantic import BaseModel, field_validator

from ...utils.ops import call_field_or_method
from .activity import ActivityPayload
from .hrv import HrvPayload
from .monitoring import MonitoringPayload
from .sleep import SleepPayload


class WellnessPayload(BaseModel):
    sleep: list[SleepPayload] = []
    hrv: list[HrvPayload] = []
    activities: list[ActivityPayload] = []
    monitoring: MonitoringPayload = MonitoringPayload()

    @field_validator("sleep", "hrv", "activities", mode="after")
    def _sort_and_check_time_ranges(cls, v):
        # sort elements
        ordered = sorted(v, key=lambda item: item.time_range().start)

        # remove consecutive duplicates
        dedup = [next(group) for _, group in groupby(ordered)]

        # check no overlaps
        for prev, curr in pairwise(dedup):
            prev_timerange = call_field_or_method(prev, "time_range")
            curr_timerange = call_field_or_method(curr, "time_range")
            if prev_timerange.overlaps(curr_timerange):
                raise ValueError(f"overlap: {prev_timerange} and {curr_timerange}")

        return dedup
