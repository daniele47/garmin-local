from pydantic import BaseModel


class GpxTrackPoint(BaseModel):
    latitude: ...


class GpxPayload(BaseModel):
    tracks: list[GpxTrackPoint] = []
