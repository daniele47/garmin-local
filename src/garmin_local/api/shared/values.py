from typing import Annotated, Literal

from pydantic import Field, NonNegativeFloat, NonNegativeInt

# Monitoring
AltitudeMeters = Annotated[float, Field(ge=-500, le=10_000)]
HeartRateValue = Annotated[int, Field(gt=0, le=250)]
HrvValue = Annotated[int, Field(ge=0, le=500)]
OxygenSaturationValue = Annotated[int, Field(gt=0, le=100)]
RespirationRate = Annotated[float, Field(gt=0, le=100)]

# Literals
HrvStatus = Literal["none", "balanced", "unbalanced", "low"]
SleepLevel = Literal["deep", "light", "rem", "awake", "unmeasurable"]
Sport = Literal["walking", "running", "cycling", "floor_climbing"]
SubSport = Literal["gravel_cycling", "generic"]
SplitKind = Literal["run", "walk", "idle"]

# Numerals
FractionalPercentage = Annotated[float, Field(ge=0, le=100)]
Percentage = Annotated[int, Field(ge=0, le=100)]
TrainingScore = Annotated[float, Field(ge=0, le=5)]
Count = NonNegativeInt

# Units
Meters = NonNegativeFloat
MilliMeters = NonNegativeFloat
Seconds = NonNegativeFloat
MilliSeconds = NonNegativeFloat
MetersPerSecond = NonNegativeFloat
KiloCalorie = NonNegativeInt
Watts = NonNegativeInt
Joules = NonNegativeInt
Cycles = NonNegativeInt
CyclesPerMinute = NonNegativeFloat

# Bounded Units
Celsius = Annotated[float, Field(ge=-50, le=100)]
Latitude = Annotated[float, Field(ge=-90, le=90)]
Longitude = Annotated[float, Field(ge=-180, le=180)]
