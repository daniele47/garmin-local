from typing import Annotated, Literal

from pydantic import Field, NonNegativeFloat, NonNegativeInt

# Monitoring
ElevationValue = Annotated[float, Field(ge=-500, le=10_000)]
HeartRateValue = Annotated[int, Field(gt=0, le=250)]
HrvValue = Annotated[int, Field(ge=0, le=500)]
OxygenSaturationValue = Annotated[int, Field(gt=0, le=100)]
RespirationValue = Annotated[float, Field(gt=0, le=100)]

# Score
FractionalPercentage = Annotated[float, Field(ge=0, le=100)]
Percentage = Annotated[int, Field(ge=0, le=100)]
TrainingScore = Annotated[float, Field(ge=0, le=5)]

# Literals
HrvStatus = Literal["none"]
SleepLevel = Literal["deep", "light", "rem", "awake"]
Sport = Literal["walking", "running", "cycling", "floor_climbing"]

# Numerals
Count = NonNegativeInt

# Units
Meters = NonNegativeFloat
MilliMeters = NonNegativeFloat
Seconds = NonNegativeFloat
MilliSeconds = NonNegativeFloat
MetersPerSecond = NonNegativeFloat
Celsius = float
KiloCalorie = NonNegativeInt
Watts = NonNegativeInt
Joules = NonNegativeInt
