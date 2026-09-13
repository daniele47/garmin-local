from typing import Annotated, Literal

from pydantic import Field

# Monitoring
ElevationValue = Annotated[float, Field(ge=-500, le=10_000)]
HeartRateValue = Annotated[int, Field(gt=0, le=250)]
OxygenSaturationValue = Annotated[int, Field(gt=0, le=100)]
RespirationValue = Annotated[float, Field(gt=0, le=100)]

# Score
FractionScore = Annotated[float, Field(ge=0, le=100)]
Score = Annotated[int, Field(ge=0, le=100)]

# Others
HrvValue = Annotated[int, Field(ge=0, le=500)]
AwakeningCount = Annotated[int, Field(ge=0, le=50)]

# Literals
SleepLevel = Literal["deep", "light", "rem", "awake"]
