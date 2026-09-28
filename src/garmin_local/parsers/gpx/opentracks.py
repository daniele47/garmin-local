import xml.etree.ElementTree as ET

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

    sport_map = {"biking": "cycling", "running": "running", "walking": "walking"}
    session = {
        "sport": sport_map[track.find("type").text],
        "total_distance": float(stats.find("Distance").text),
        "total_timer_time": float(stats.find("TimerTime").text),
        "total_moving_time": float(stats.find("MovingTime").text),
        "max_speed": float(stats.find("MaxSpeed").text),
    }
    points = []

    for point in track.findall("trkseg/trkpt"):
        extensions = point.find("extensions")

        points.append(
            {
                "latitude": float(point.attrib["lat"]),
                "longitude": float(point.attrib["lon"]),
                "altitude": float(point.find("ele").text),
                "timestamp": datetime.fromisoformat(point.find("time").text),
                "speed": float(extensions.find("TrackPointExtension/speed").text),
            }
        )

    if len(points) == 0:
        raise EmptyPayloadError("No points specified for opentracks gpx file!")

    result["sessions"] = [session]
    result["points"] = points
    result["sessions"]["time_range"] = {"start": points[0]["timestamp"], "end": points[-1]["timestamp"]}

    if validate:
        return ActivityPayload.model_validate(result)
    return result
