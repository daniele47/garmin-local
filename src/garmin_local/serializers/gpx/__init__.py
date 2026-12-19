from pathlib import Path

from gpxpy.gpx import GPX, GPXTrack, GPXTrackPoint, GPXTrackSegment, GPXWaypoint
from lxml import etree
from pydantic import validate_call

from ...api.gpx import GpxPayload

GPX_NS = "http://www.topografix.com/GPX/1/1"
XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"


def _collapse_trkpt_lines(root: etree._Element) -> None:
    for trkpt in root.iter(f"{{{GPX_NS}}}trkpt"):
        trkpt.text = None
        for child in trkpt:
            child.tail = None


@validate_call(validate_return=True)
def serialize_payload_gpx_into_gpx(payload: GpxPayload, into_file: Path | None = None) -> str | None:
    # initialize empty gpx elements
    gpx = GPX()
    track = GPXTrack(name=payload.name)
    segment = GPXTrackSegment()

    # insert points in segment
    for point in payload.points:
        segment.points.append(
            GPXTrackPoint(
                latitude=point.latitude,
                longitude=point.longitude,
                elevation=point.altitude,
                time=point.timestamp,
            )
        )

    # insert waypoints into gpx
    for waypoint in payload.waypoints:
        gpx.waypoints.append(
            GPXWaypoint(
                latitude=waypoint.latitude,
                longitude=waypoint.longitude,
                name=waypoint.name,
                type=waypoint.kind,
            )
        )

    # insert segment into gpx and serialize to xml
    track.segments.append(segment)
    gpx.tracks.append(track)

    root = etree.fromstring(gpx.to_xml().encode("utf-8"))
    _collapse_trkpt_lines(root)
    xml = etree.tostring(
        root,
        pretty_print=True,
        xml_declaration=True,
        encoding="UTF-8",
    ).decode("utf-8")

    # write to file or return xml
    if into_file is None:
        return xml
    into_file.write_text(xml)
