from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field
from sortedcontainers_pydantic import SortedDict

HeartRateValue = Annotated[int, Field(ge=0, le=250)]
ElevationValue = Annotated[float, Field(ge=-500, le=10_000)]
RespirationValue = Annotated[float, Field(ge=0, le=100)]
OxygenSaturationValue = Annotated[int, Field(ge=0, le=100)]
StressLevelValue = Annotated[int, Field(ge=0, le=100)]
BodyBatteryValue = Annotated[int, Field(ge=0, le=100)]
FloorUpValue = Annotated[int, Field(ge=0, le=10_000)]
StepValue = Annotated[int, Field(ge=0, le=10_000)]
DistanceValue = Annotated[float, Field(ge=0, le=10_000)]
CalorieValue = Annotated[int, Field(ge=0, le=1_000)]
IntenseMinValue = Annotated[int, Field(ge=0, le=1_500)]


class MonitoringPayload(BaseModel):
    # EVENT STATISTICS, perfectly record only a moment in time
    heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
    elevation: SortedDict[datetime, ElevationValue] = SortedDict()
    respiration_rate: SortedDict[datetime, RespirationValue] = SortedDict()
    oxygen_saturation_rate: SortedDict[datetime, OxygenSaturationValue] = SortedDict()
    stress_level_rate: SortedDict[datetime, StressLevelValue] = SortedDict()
    body_battery_rate: SortedDict[datetime, BodyBatteryValue] = SortedDict()

    # DELTA TIME STATISTICS, which should at worse have record gaps of 1 day
    # No hard restriction though ;-)
    floors_up: SortedDict[datetime, FloorUpValue] = SortedDict()
    steps: SortedDict[datetime, StepValue] = SortedDict()
    distance: SortedDict[datetime, DistanceValue] = SortedDict()
    calories: SortedDict[datetime, CalorieValue] = SortedDict()
    # intense minutes = low_intensity_min + 2 * high_intensity_min
    low_intensity_min: SortedDict[datetime, IntenseMinValue] = SortedDict()
    high_intensity_min: SortedDict[datetime, IntenseMinValue] = SortedDict()
    # resting heart rate stats
    current_day_resting_heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
    total_resting_heart_rate: SortedDict[datetime, HeartRateValue] = SortedDict()
