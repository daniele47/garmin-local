import logging
from pathlib import Path

from gpxpy import parse as gpxparse
from pydantic import validate_call

from ...api.gpx import GpxPayload

type GpxInput = str | Path


_LOG = logging.getLogger(__name__)


def parse_gpx_into_content(gpx_input: GpxInput) -> str:
    if isinstance(gpx_input, str):
        return gpx_input
    return gpx_input.read_text()


@validate_call(validate_return=True)
def parse_gpx_into_gpx_payload(gpx_input: GpxInput, validate: bool = False) -> dict | GpxPayload:
    gpx_content = parse_gpx_into_content(gpx_input)

    result = {}
    points = result.setdefault("points", [])
    waypoints = result.setdefault("waypoints", [])
    parsed_gpx = gpxparse(gpx_content)

    if len(parsed_gpx.tracks) != 1:
        _LOG.warning("Gpx input has more then 1 track, ignoring all but the first one!")

    result["name"] = parsed_gpx.tracks[0].name

    for segment in parsed_gpx.tracks[0].segments:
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
                "name": waypoint.name,
                "kind": waypoint.type.lower(),
            }
        )

    if validate:
        return GpxPayload.model_validate(result)
    return result
