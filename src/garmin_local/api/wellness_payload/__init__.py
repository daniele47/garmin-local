from pydantic import BaseModel
from .sleep import SleepPayload


class WellnessPayload(BaseModel):
    sleep: list[SleepPayload] = []
