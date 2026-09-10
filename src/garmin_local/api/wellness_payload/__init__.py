from ..base import ImmutableModel
from .sleep import SleepPayload
from .hrv import HrvPayload


class WellnessPayload(ImmutableModel):
    sleep: list[SleepPayload] = []
    hrv: list[HrvPayload] = []
