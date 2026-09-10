from pydantic import BaseModel
from .sleep import SleepPayload
from .hrv import HrvPayload


class WellnessPayload(BaseModel):
    sleep: list[SleepPayload] = []
    hrv: list[HrvPayload] = []

    # TODO:
    # - mode <> "before" : sort lists by the start time range
    # - mode <> "after"  : check there are NO overlapping time_ranges
