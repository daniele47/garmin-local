from pathlib import Path

from gpxpy import parse as gpxparse
from pydantic import ConfigDict, validate_call

from ...api.gpx import GpxPayload

type GpxInput = str | Path


def parse_gpx_into_content(gpx_input: GpxInput) -> str:
    if isinstance(gpx_input, str):
        return gpx_input
    return gpx_input.read_text()


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_gpx_into_gpx_payload(gpx_input: GpxInput, validate: bool = False) -> dict | GpxPayload:
    gpx_content = parse_gpx_into_content(gpx_input)

    result = {}
    points = result.setdefault("points", [])
    waypoints = result.setdefault("waypoints", [])

    parsed_gpx = gpxparse(gpx_content)
    for track in parsed_gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                points.append(
                    {
                        "latitude": point.latitude,
                        "longitude": point.longitude,
                        "altitude": point.elevation,
                        "timestamp": point.time,
                    }
                )

    for waypoint in parsed_gpx.waypoints:
        waypoints.append(
            {
                "latitude": waypoint.latitude,
                "longitude": waypoint.longitude,
                "altitude": waypoint.elevation,
                "timestamp": waypoint.time,
                "name": waypoint.name,
                "kind": waypoint.type,
            }
        )

    if validate:
        return GpxPayload.model_validate(result)
    return result
