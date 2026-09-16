from datetime import datetime

from pydantic import BaseModel

from .shared.values import ElevationMeters, Latitude, Longitude


class GpxPoint(BaseModel):
    latitude: Latitude
    longitude: Longitude
    elevation: ElevationMeters | None = None
    timestamp: datetime | None = None


class GpxPayload(BaseModel):
    points: list[GpxPoint] = []
