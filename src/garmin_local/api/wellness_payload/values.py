from typing import Annotated, Literal

from pydantic import Field, NonNegativeInt, PositiveInt

# Monitoring
ElevationValue = Annotated[float, Field(ge=-500, le=10_000)]
HeartRateValue = Annotated[int, Field(gt=0, le=250)]
HrvValue = Annotated[int, Field(ge=0, le=500)]
OxygenSaturationValue = Annotated[int, Field(gt=0, le=100)]
RespirationValue = Annotated[float, Field(gt=0, le=100)]

# Score
FractionalScore = Annotated[float, Field(ge=0, le=100)]
Score = Annotated[int, Field(ge=0, le=100)]

# Literals
SleepLevel = Literal["deep", "light", "rem", "awake"]
Sport = Literal["walking", "running", "cycling", "floor_climbing"]

# Numerals
NonZeroCount = PositiveInt
Count = NonNegativeInt
