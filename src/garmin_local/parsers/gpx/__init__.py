from io import StringIO
from pathlib import Path
from typing import TypeAlias

from gpxpy import parse as gpxparse
from pydantic import ConfigDict, validate_call

from garmin_local.api.gpx import GpxPayload

GpxInput: TypeAlias = str | Path | StringIO


def parse_gpx_into_content(gpx_input: GpxInput):
    if isinstance(gpx_input, StringIO):
        return gpx_input
    if isinstance(gpx_input, str):
        gpx_input = Path(gpx_input)
    return Path(gpx_input).read_text()


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_gpx_into_gpx_payload(gpx_input: GpxInput, validate: bool = False) -> dict | GpxPayload:
    gpx_content = parse_gpx_into_content(gpx_input)

    result = {}
    points = result.setdefault("points", [])

    parsed_gpx = gpxparse(gpx_content)
    for track in parsed_gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                points.append(
                    {
                        "latitude": point.latitude,
                        "longitude": point.longitude,
                        "elevation": point.elevation,
                        "timestamp": point.time,
                    }
                )

    if validate:
        return GpxPayload.model_validate(result)
    return result
