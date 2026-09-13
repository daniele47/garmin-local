from datetime import datetime

from pydantic import BaseModel, PositiveInt
from sortedcontainers_pydantic import SortedDict

from ...utils.ops import insert_with_crash_on_conflict
from .values import *


class MonitoringPayload(BaseModel):
    # EVENT STATISTICS, perfectly record only a moment in time
    heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
    elevation: SortedDict[datetime, ElevationValue] = SortedDict()
    respiration_rate: SortedDict[datetime, RespirationValue] = SortedDict()
    oxygen_saturation: SortedDict[datetime, OxygenSaturationValue] = SortedDict()
    stress_level: SortedDict[datetime, Score] = SortedDict()
    body_battery: SortedDict[datetime, Score] = SortedDict()

    # DELTA TIME STATISTICS, which should at worse have record gaps of 1 day
    # No hard restriction though ;-)
    floors_up: SortedDict[datetime, PositiveInt] = SortedDict()
    steps: SortedDict[datetime, PositiveInt] = SortedDict()
    calories: SortedDict[datetime, PositiveInt] = SortedDict()
    # intense minutes = low_intensity_min + 2 * high_intensity_min
    low_intensity_min: SortedDict[datetime, PositiveInt] = SortedDict()
    high_intensity_min: SortedDict[datetime, PositiveInt] = SortedDict()
    # resting heart rate stats
    current_day_resting_heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
    total_resting_heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()


__FIELDS = [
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
    for field in __FIELDS:
        target = into.setdefault(field, {})
        for timestamp, value in (other.get(field) or {}).items():
            insert_with_crash_on_conflict(target, timestamp, value)
    return into
