from pydantic import BaseModel
from sortedcontainers import SortedDict
from datetime import datetime
from .sleep import SleepPayload


class WellnessPayload(BaseModel):
    sleep: list[SleepPayload] = []
    hrv: SortedDict[datetime, int] = SortedDict()
