from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field
from sortedcontainers_pydantic import SortedDict

HeartRateValue = Annotated[int, Field(ge=0, le=250)]
ElevationValue = Annotated[float, Field(ge=-500, le=10000)]
RespirationValue = Annotated[float, Field(ge=0, le=100)]
OxygenSaturationValue = Annotated[int, Field(ge=0, le=100)]
StressLevelValue = Annotated[int, Field(ge=0, le=100)]
BodyBatteryValue = Annotated[int, Field(ge=0, le=100)]


class MonitoringPayload(BaseModel):
    heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
    elevation: SortedDict[datetime, ElevationValue] = SortedDict()
    respiration_rate: SortedDict[datetime, RespirationValue] = SortedDict()
    oxygen_saturation_rate: SortedDict[datetime, OxygenSaturationValue] = SortedDict()
    stress_level_rate: SortedDict[datetime, StressLevelValue] = SortedDict()
    body_battery_rate: SortedDict[datetime, BodyBatteryValue] = SortedDict()
