from sortedcontainers_pydantic import SortedDict
from datetime import datetime
from .sleep import SleepPayload
from ..base import ImmutableModel


class WellnessPayload(ImmutableModel):
    sleep: list[SleepPayload] = []
    hrv: SortedDict[datetime, int] = SortedDict()
