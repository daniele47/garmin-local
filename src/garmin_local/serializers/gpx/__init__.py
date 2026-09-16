from pathlib import Path

from gpxpy.gpx import GPX, GPXTrack, GPXTrackPoint, GPXTrackSegment
from pydantic import validate_call

from garmin_local.api.gpx import GpxPayload


@validate_call(validate_return=True)
def serialize_payload_gpx_into_gpx(payload: GpxPayload, into_file: Path | None = None) -> str | None:
    # initialize empty gpx elements
    gpx = GPX()
    track = GPXTrack()
    segment = GPXTrackSegment()

    # insert points in segment
    for point in payload.points:
        segment.points.append(
            GPXTrackPoint(
                latitude=point.latitude,
                longitude=point.longitude,
                elevation=point.elevation,
                time=point.timestamp,
            )
        )

    # insert segment into gpx and serialize to xml
    track.segments.append(segment)
    gpx.tracks.append(track)
    xml = gpx.to_xml()

    # write to file or return xml
    if into_file is None:
        return xml
    into_file.write_text(xml)
