#!/bin/env python

from datetime import datetime, timezone
from math import atan2, cos, radians, sin, sqrt
from pathlib import Path
from sys import argv
from xml.etree import ElementTree as ET

from garmin_local.api.gpx import GpxPayload, GpxPoint
from garmin_local.parsers.gpx import parse_gpx_into_gpx_payload

# Namespaces (must match OpenTracks exactly)
NS = {
    "": "http://www.topografix.com/GPX/1/1",
    "topografix": "http://www.topografix.com/GPX/Private/TopoGrafix/0/1",
    "xsi": "http://www.w3.org/2001/XMLSchema-instance",
    "opentracks": "http://opentracksapp.com/xmlschemas/v1",
    "gpxtpx": "http://www.garmin.com/xmlschemas/TrackPointExtension/v2",
    "gpxtrkx": "http://www.garmin.com/xmlschemas/TrackStatsExtension/v1",
    "cluetrust": "http://www.cluetrust.com/Schemas/",
    "pwr": "http://www.garmin.com/xmlschemas/PowerExtension/v1",
}

for prefix, uri in NS.items():
    ET.register_namespace(prefix if prefix else "", uri)


def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distance in meters between two GPS points."""
    R = 6371000
    phi1, phi2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlambda = radians(lon2 - lon1)
    a = sin(dphi / 2) ** 2 + cos(phi1) * cos(phi2) * sin(dlambda / 2) ** 2
    return 2 * R * atan2(sqrt(a), sqrt(1 - a))


def _derive_speed(prev: GpxPoint, curr: GpxPoint) -> float | None:
    """Speed in m/s between two points."""
    if prev.timestamp is None or curr.timestamp is None:
        return None
    dt = (curr.timestamp - prev.timestamp).total_seconds()
    if dt <= 0:
        return None
    dist = _haversine(prev.latitude, prev.longitude, curr.latitude, curr.longitude)
    return dist / dt


def _format_time(dt: datetime) -> str:
    """ISO 8601 with milliseconds and offset."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone().isoformat(timespec="milliseconds")


def serialize_payload_gpx_into_opentracks(
    payload: GpxPayload,
    into_file: Path | None = None,
) -> str | None:
    gpx = ET.Element(
        "gpx",
        {
            "version": "1.1",
            "creator": "OpenTracks",
            "xmlns": NS[""],
            "xmlns:topografix": NS["topografix"],
            "xmlns:xsi": NS["xsi"],
            "xmlns:opentracks": NS["opentracks"],
            "xmlns:gpxtpx": NS["gpxtpx"],
            "xmlns:gpxtrkx": NS["gpxtrkx"],
            "xmlns:cluetrust": NS["cluetrust"],
            "xmlns:pwr": NS["pwr"],
        },
    )

    trk = ET.SubElement(gpx, "trk")
    ET.SubElement(trk, "name").text = payload.points[0].timestamp.isoformat() if payload.points and payload.points[0].timestamp else ""
    ET.SubElement(trk, "desc").text = ""
    ET.SubElement(trk, "type").text = "biking"

    trkseg = ET.SubElement(trk, "trkseg")

    prev: GpxPoint | None = None
    for point in payload.points:
        trkpt = ET.SubElement(
            trkseg,
            "trkpt",
            {
                "lat": str(point.latitude),
                "lon": str(point.longitude),
            },
        )

        if point.elevation is not None:
            ET.SubElement(trkpt, "ele").text = str(point.elevation)

        if point.timestamp is not None:
            ET.SubElement(trkpt, "time").text = _format_time(point.timestamp)

        extensions = ET.SubElement(trkpt, "extensions")

        if prev is not None:
            speed = _derive_speed(prev, point)
            if speed is not None:
                tp_ext = ET.SubElement(extensions, "gpxtpx:TrackPointExtension")
                ET.SubElement(tp_ext, "gpxtpx:speed").text = f"{speed:.2f}"

        prev = point

    xml = ET.tostring(gpx, encoding="unicode", xml_declaration=False)
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n' + xml

    if into_file is None:
        return xml
    into_file.write_text(xml)
    return None


try:
    gpx = GpxPayload.model_validate_json(Path(argv[1]).read_text())
except:
    gpx = parse_gpx_into_gpx_payload(Path(argv[1]), validate=True)
opentracks = serialize_payload_gpx_into_opentracks(gpx)
print(opentracks)
