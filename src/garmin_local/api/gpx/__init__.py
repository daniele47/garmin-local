from datetime import datetime

from pydantic import BaseModel, model_validator

from ..shared.values import ElevationMeters, Latitude, Longitude


class GpxPoint(BaseModel):
    latitude: Latitude
    longitude: Longitude
    elevation: ElevationMeters | None = None
    timestamp: datetime | None = None


class GpxPayload(BaseModel):
    points: list[GpxPoint] = []

    @model_validator(mode="after")
    def _check_timestamps(self):
        if not self.points:
            return self
        has_ts = [p.timestamp is not None for p in self.points]
        if any(has_ts) and not all(has_ts):
            raise ValueError("Gpx points either all have timestamps or none do!")
        return self
