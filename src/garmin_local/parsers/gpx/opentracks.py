import xml.etree.ElementTree as ET
from datetime import datetime

from pydantic import ConfigDict, validate_call

from garmin_local.errors import EmptyPayloadError

from ...api.wellness.activity import ActivityPayload
from ..gpx import GpxInput, parse_gpx_into_content


@validate_call(config=ConfigDict(arbitrary_types_allowed=True), validate_return=True)
def parse_opentracks_gpx_into_activity_payload(gpx_input: GpxInput, validate: bool = False) -> dict | ActivityPayload:
    gpx_content = parse_gpx_into_content(gpx_input)
    result = {}

    # parse xml content
    root = ET.fromstring(gpx_content)
    for e in root.iter():
        e.tag = e.tag.split("}")[-1]
    track = root.find("trk")
    stats = track.find("extensions/TrackStatsExtension")

    # parse session
    sport_map = {"biking": "cycling", "running": "running", "walking": "walking"}
    session = {
        "sport": sport_map[track.find("type").text],
        "total_distance": float(stats.find("Distance").text),
        "total_moving_time": float(stats.find("MovingTime").text),
        "max_speed": float(stats.find("MaxSpeed").text),
    }
    timer_time = stats.find("TimerTime")
    if timer_time is not None:
        session["total_timer_time"] = float(timer_time.text)

    # parse points
    points = {}
    min_date = None
    max_date = None
    for point in track.findall("trkseg/trkpt"):
        extensions = point.find("extensions")
        timestamp = datetime.fromisoformat(point.find("time").text)
        if min_date is None or timestamp < min_date:
            min_date = timestamp
        if max_date is None or timestamp > max_date:
            max_date = timestamp
        points[timestamp] = {
            "latitude": float(point.attrib["lat"]),
            "longitude": float(point.attrib["lon"]),
            "altitude": float(point.find("ele").text),
            "speed": float(extensions.find("TrackPointExtension/speed").text),
        }

    if len(points) == 0:
        raise EmptyPayloadError("No points specified for opentracks gpx file!")

    session["time_range"] = {"start": min_date, "end": max_date}
    result["sessions"] = [session]
    result["points"] = points

    if validate:
        return ActivityPayload.model_validate(result)
    return result
