from datetime import datetime

from pydantic import BaseModel
from sortedcontainers_pydantic import SortedDict

from ...utils.ops import insert_with_crash_on_conflict
from ..shared.values import Count, ElevationMeters, HeartRateValue, OxygenSaturationValue, Percentage, RespirationRate


class MonitoringPayload(BaseModel):
    # EVENT STATISTICS, perfectly record only a moment in time
    heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
    elevation: SortedDict[datetime, ElevationMeters] = SortedDict()
    respiration_rate: SortedDict[datetime, RespirationRate] = SortedDict()
    oxygen_saturation: SortedDict[datetime, OxygenSaturationValue] = SortedDict()
    stress_level: SortedDict[datetime, Percentage] = SortedDict()
    body_battery: SortedDict[datetime, Percentage] = SortedDict()

    # DELTA TIME STATISTICS, which should at worse have record gaps of 1 day
    # No hard restriction though ;-)
    floors_up: SortedDict[datetime, Count] = SortedDict()
    floors_down: SortedDict[datetime, Count] = SortedDict()
    steps: SortedDict[datetime, Count] = SortedDict()
    calories: SortedDict[datetime, Count] = SortedDict()
    # intense minutes = low_intensity_min + 2 * high_intensity_min
    moderate_activity_minutes: SortedDict[datetime, Count] = SortedDict()
    vigorous_activity_minutes: SortedDict[datetime, Count] = SortedDict()
    # resting heart rate stats
    current_day_resting_heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
    total_resting_heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()


def merge_monitoring_payloads(into: dict, other: dict) -> dict:
    for field in MonitoringPayload.model_fields:
        target = into.setdefault(field, {})
        for timestamp, value in (other.get(field) or {}).items():
            insert_with_crash_on_conflict(target, timestamp, value)
    return into
