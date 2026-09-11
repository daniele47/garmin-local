from pydantic import BaseModel

from .hrv import HrvPayload
from .sleep import SleepPayload


class WellnessPayload(BaseModel):
    sleep: list[SleepPayload] = []
    hrv: list[HrvPayload] = []

    # TODO:
    # - mode <> "before" : sort lists by the start time range
    # - mode <> "after"  : check there are NO overlapping time_ranges
