import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from math import radians, sin, cos, sqrt, atan2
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
      - Speed is computed from distance over a default 1-hour virtual partner
        pace unless specified otherwise.
    """
    # Course requires a speed for the virtual partner timestamps.
    # Default: assume the course is ridden at 25 km/h (~6.94 m/s).
    VIRTUAL_PARTNER_SPEED_MPS = 25.0 / 3.6  # ~6.944 m/s

    encoder = Encoder()

    # --- File ID (mandatory first message) ---
    encoder.on_mesg(
        Profile["mesg_num"]["FILE_ID"],
        {
            "type": "course",
            "manufacturer": "development",
            "product": 1,
            "serial_number": 0,
            "time_created": datetime.now(tz=timezone.utc),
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

    # --- Build records with cumulative distance and synthetic timestamps ---
    start_time = datetime(2024, 1, 1, tzinfo=timezone.utc)
    elapsed = 0.0
    cumulative_distance = 0.0

    prev_lat = None
    prev_lon = None

    for pt in points:
        if prev_lat is not None:
            seg_dist = haversine(prev_lat, prev_lon, pt["lat"], pt["lon"])
            cumulative_distance += seg_dist
            # Advance virtual partner clock based on the chosen speed
            elapsed += seg_dist / VIRTUAL_PARTNER_SPEED_MPS

        timestamp = start_time + timedelta(seconds=elapsed)

        record = {
            "timestamp": timestamp,
            "position_lat": deg_to_semicircles(pt["lat"]),
            "position_long": deg_to_semicircles(pt["lon"]),
            "altitude": pt["ele"],
            "distance": cumulative_distance,
        }

        encoder.on_mesg(Profile["mesg_num"]["RECORD"], record)

        prev_lat = pt["lat"]
        prev_lon = pt["lon"]

    # --- Lap message (one lap, total distance) ---
    total_time = elapsed if elapsed > 0 else 1.0
    encoder.on_mesg(
        Profile["mesg_num"]["LAP"],
        {
            "timestamp": start_time + timedelta(seconds=total_time),
            "start_time": start_time,
            "total_elapsed_time": total_time,
            "total_timer_time": total_time,
            "total_distance": cumulative_distance,
            "sport": "cycling",
            "sub_sport": "gravel_cycling",
        },
    )

    # --- Event message to signal course end ---
    encoder.on_mesg(
        Profile["mesg_num"]["EVENT"],
        {
            "timestamp": start_time + timedelta(seconds=total_time),
            "event": "timer",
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
