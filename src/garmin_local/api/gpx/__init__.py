from datetime import datetime
from itertools import pairwise

from pydantic import BaseModel, model_validator

from ..shared.values import AltitudeMeters, Latitude, Longitude, WaypointKind


class GpxPoint(BaseModel):
    latitude: Latitude
    longitude: Longitude
    altitude: AltitudeMeters
    timestamp: datetime | None = None


class GpxWayPoint(BaseModel):
    name: str
    kind: WaypointKind
    latitude: Latitude
    longitude: Longitude


class GpxPayload(BaseModel):
    name: str | None = None
    waypoints: list[GpxWayPoint] = []
    points: list[GpxPoint] = []

    @model_validator(mode="after")
    def _check_timestamps(self):
        if not self.points:
            return self

        has_ts = [p.timestamp is not None for p in self.points]
        if any(has_ts) and not all(has_ts):
            raise ValueError("Gpx points either all have timestamps or none do!")

        if all(has_ts):
            for i, (prev, curr) in enumerate(pairwise(self.points)):
                if prev.timestamp >= curr.timestamp:
                    raise ValueError(f"Point {i} ({prev.timestamp}) is after or at the same time of point {i + 1} ({curr.timestamp})")

        return self
