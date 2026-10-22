from itertools import groupby, pairwise

from pydantic import BaseModel, field_validator

from ...utils.ops import call_field_or_method
from ..shared.time_range import TimeRange
from .activity import ActivityPayload
from .hrv import HrvPayload
from .monitoring import MonitoringPayload, merge_monitoring_payloads
from .sleep import SleepPayload


class WellnessPayload(BaseModel):
    sleep: list[SleepPayload] = []
    hrv: list[HrvPayload] = []
    activity: list[ActivityPayload] = []
    monitoring: MonitoringPayload = MonitoringPayload()

    @field_validator("sleep", "hrv", "activity", mode="after")
    def _sort_and_check_time_ranges(cls, v):
        # sort elements
        non_empty = (item for item in v if item.time_range() is not None)
        ordered = sorted(non_empty, key=lambda item: item.time_range().start)

        # remove consecutive duplicates (leave only last of equal elements)
        def _dedup_key(item):
            if isinstance(item, HrvPayload):
                return ("hrv", tuple(item.values.items()))
            return item

        def _pick(group):
            items = list(group)
            if not isinstance(items[0], HrvPayload):
                return items[-1]
            statuses = {item.stats.status for item in items if item.stats.status is not None and item.stats.status != "none"}
            if len(statuses) > 1:
                raise ValueError(f"conflicting hrv statuses: {statuses}")
            status = next(iter(statuses), "none")
            return items[-1].model_copy(update={"status": status})

        dedup = [_pick(group) for _, group in groupby(ordered, key=_dedup_key)]

        # check no overlaps
        for prev, curr in pairwise(dedup):
            prev_timerange = call_field_or_method(prev, "time_range")
            curr_timerange = call_field_or_method(curr, "time_range")
            if prev_timerange.overlaps(curr_timerange):
                raise ValueError(f"overlap: {prev_timerange} and {curr_timerange}")

        return dedup

    def time_range(self) -> TimeRange | None:
        time_ranges = (tr for entry in (*self.sleep, *self.hrv, *self.activity, self.monitoring) if (tr := entry.time_range()) is not None)
        earliest = None
        latest = None
        for tr in time_ranges:
            if earliest is None or tr.start < earliest:
                earliest = tr.start
            if latest is None or tr.end > latest:
                latest = tr.end
        if earliest is None or latest is None:
            return None
        return TimeRange(start=earliest, end=latest)


def merge_wellness_payloads(into: dict, other: dict) -> dict:
    for list_field in ["sleep", "hrv", "activity"]:
        target = into.setdefault(list_field, [])
        target.extend(other.get(list_field) or [])
    merge_monitoring_payloads(into.setdefault("monitoring", {}), other.get("monitoring") or {})
    return into
