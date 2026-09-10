from pydantic import BaseModel
from .sleep import SleepPayload
from .hrv import HrvPayload


class WellnessPayload(BaseModel):
    sleep: list[SleepPayload] = []
    hrv: list[HrvPayload] = []
