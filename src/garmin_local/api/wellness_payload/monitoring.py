from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field
from sortedcontainers_pydantic import SortedDict

from ...utils.ops import insert_with_crash_on_conflict

HeartRateValue = Annotated[int, Field(ge=1, le=250)]
ElevationValue = Annotated[float, Field(ge=-500, le=10_000)]
RespirationValue = Annotated[float, Field(ge=0.01, le=100)]
OxygenSaturationValue = Annotated[int, Field(ge=1, le=100)]
StressLevelValue = Annotated[int, Field(ge=0, le=100)]
BodyBatteryValue = Annotated[int, Field(ge=0, le=100)]
FloorUpValue = Annotated[int, Field(ge=1)]
StepValue = Annotated[int, Field(ge=1)]
DistanceValue = Annotated[float, Field(ge=0.01)]
CalorieValue = Annotated[int, Field(ge=1)]
IntenseMinValue = Annotated[int, Field(ge=1)]


class MonitoringPayload(BaseModel):
    # EVENT STATISTICS, perfectly record only a moment in time
    heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
    elevation: SortedDict[datetime, ElevationValue] = SortedDict()
    respiration_rate: SortedDict[datetime, RespirationValue] = SortedDict()
    oxygen_saturation: SortedDict[datetime, OxygenSaturationValue] = SortedDict()
    stress_level: SortedDict[datetime, StressLevelValue] = SortedDict()
    body_battery: SortedDict[datetime, BodyBatteryValue] = SortedDict()

    # DELTA TIME STATISTICS, which should at worse have record gaps of 1 day
    # No hard restriction though ;-)
    floors_up: SortedDict[datetime, FloorUpValue] = SortedDict()
    steps: SortedDict[datetime, StepValue] = SortedDict()
    calories: SortedDict[datetime, CalorieValue] = SortedDict()
    # intense minutes = low_intensity_min + 2 * high_intensity_min
    low_intensity_min: SortedDict[datetime, IntenseMinValue] = SortedDict()
    high_intensity_min: SortedDict[datetime, IntenseMinValue] = SortedDict()
    # resting heart rate stats
    current_day_resting_heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
    total_resting_heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()


__FIELDS__ = [
    "heart_rate",
    "elevation",
    "respiration_rate",
    "oxygen_saturation",
    "stress_level",
    "body_battery",
    "floors_up",
    "steps",
    "calories",
    "low_intensity_min",
    "high_intensity_min",
    "current_day_resting_heart_rate",
    "total_resting_heart_rate",
]


def merge_monitoring_payloads(into: dict, other: dict) -> dict:
    for field in __FIELDS__:
        target = into.setdefault(field, {})
        for timestamp, value in (other.get(field) or {}).items():
            insert_with_crash_on_conflict(target, timestamp, value)

    return into
