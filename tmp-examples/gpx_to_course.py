import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone, UTC
from math import atan2, cos, radians, sin, sqrt

from garmin_fit_sdk import Encoder, Profile


# ---------------------------------------------------------------------------
# GPX parsing (latitude, longitude, elevation only)
# ---------------------------------------------------------------------------
def parse_gpx_points(gpx_path):
    tree = ET.parse(gpx_path)
    root = tree.getroot()
    ns = {"gpx": "http://www.topografix.com/GPX/1/1"}

    points = []
    for trkpt in root.findall(".//gpx:trkpt", ns):
        lat = trkpt.get("lat")
        lon = trkpt.get("lon")
        if lat is None or lon is None:
            raise ValueError("Missing lat/lon attribute on trkpt")

        ele_elem = trkpt.find("gpx:ele", ns)
        if ele_elem is None or ele_elem.text is None:
            raise ValueError("Missing elevation element")

        points.append(
            {
                "lat": float(lat),
                "lon": float(lon),
                "ele": float(ele_elem.text),
            }
        )

    if not points:
        raise ValueError("No track points found in GPX")

    return points


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def haversine(lat1, lon1, lat2, lon2):
    """Distance in meters between two lat/lon points."""
    R = 6371000.0
    phi1, phi2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlam = radians(lon2 - lon1)
    a = sin(dphi / 2) ** 2 + cos(phi1) * cos(phi2) * sin(dlam / 2) ** 2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))


def deg_to_semicircles(deg):
    """FIT stores coordinates as semicircles."""
    return int(deg * (2**31) / 180.0)


# ---------------------------------------------------------------------------
# Course builder
# ---------------------------------------------------------------------------
def write_course_fit(points, output_path, course_name="-"):
    """
    Assumptions:
      - GPX is proper: no gaps, no invalid data.
      - Sport = cycling, subsport = gravel_cycling.
      - Single lap, no course points.
    """
    VIRTUAL_PARTNER_SPEED_MPS = 20.0 / 3.6  # ~6.944 m/s

    encoder = Encoder()

    # --- File ID (mandatory first message) ---
    encoder.on_mesg(
        Profile["mesg_num"]["FILE_ID"],
        {
            "type": "course",
            "manufacturer": "development",
            "product": 1,
            "serial_number": 0,
            "time_created": datetime.now(tz=UTC),
        },
    )

    # --- Course message ---
    encoder.on_mesg(
        Profile["mesg_num"]["COURSE"],
        {
            "sport": "cycling",
            "sub_sport": "gravel_cycling",
            "name": course_name,
        },
    )

    # --- Event: timer start (Garmin Connect adds this) ---
    start_time = datetime(2024, 1, 1, tzinfo=UTC)

    encoder.on_mesg(
        Profile["mesg_num"]["EVENT"],
        {
            "timestamp": start_time,
            "event": "timer",
            "event_group": 0,
            "event_type": "start",
        },
    )

    # --- Record loop ---
    elapsed = 0.0
    cumulative_distance = 0.0
    total_ascent = 0.0
    total_descent = 0.0

    prev_lat = None
    prev_lon = None
    prev_ele = None
    first_lat = None
    first_lon = None
    last_lat = None
    last_lon = None

    for pt in points:
        if first_lat is None:
            first_lat = pt["lat"]
            first_lon = pt["lon"]

        if prev_lat is not None:
            seg_dist = haversine(prev_lat, prev_lon, pt["lat"], pt["lon"])
            cumulative_distance += seg_dist
            elapsed += seg_dist / VIRTUAL_PARTNER_SPEED_MPS

            d_ele = pt["ele"] - prev_ele
            if d_ele > 0:
                total_ascent += d_ele
            else:
                total_descent += -d_ele

        timestamp = start_time + timedelta(seconds=elapsed)

        encoder.on_mesg(
            Profile["mesg_num"]["RECORD"],
            {
                "timestamp": timestamp,
                "position_lat": deg_to_semicircles(pt["lat"]),
                "position_long": deg_to_semicircles(pt["lon"]),
                "altitude": pt["ele"],
                "distance": cumulative_distance,
            },
        )

        prev_lat = pt["lat"]
        prev_lon = pt["lon"]
        prev_ele = pt["ele"]
        last_lat = pt["lat"]
        last_lon = pt["lon"]

    # --- Lap message (single lap) ---
    total_time = elapsed if elapsed > 0 else 1.0
    avg_speed = cumulative_distance / total_time if total_time > 0 else 0.0

    encoder.on_mesg(
        Profile["mesg_num"]["LAP"],
        {
            "timestamp": start_time,
            "start_time": start_time,
            "total_elapsed_time": total_time,
            "total_timer_time": total_time,
            "total_distance": cumulative_distance,
            "total_ascent": int(total_ascent),
            "total_descent": int(total_descent),
            "avg_speed": avg_speed,
            "start_position_lat": deg_to_semicircles(first_lat),
            "start_position_long": deg_to_semicircles(first_lon),
            "end_position_lat": deg_to_semicircles(last_lat),
            "end_position_long": deg_to_semicircles(last_lon),
        },
    )

    # --- Event: timer stop_all ---
    encoder.on_mesg(
        Profile["mesg_num"]["EVENT"],
        {
            "timestamp": start_time + timedelta(seconds=total_time),
            "event": "timer",
            "event_group": 0,
            "event_type": "stop_all",
        },
    )

    fit_bytes = encoder.close()

    with open(output_path, "wb") as f:
        f.write(fit_bytes)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import sys

    gpx_file = sys.argv[1] if len(sys.argv) > 1 else "input.gpx"
    fit_file = sys.argv[2] if len(sys.argv) > 2 else "output.fit"

    points = parse_gpx_points(gpx_file)
    write_course_fit(points, fit_file, course_name="-")
    print(f"Wrote {len(points)} points to {fit_file}")
