import sys
import gpxpy


def breadcrumb_svg(points, size=100):
    coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
        f'<polyline points="{coords}" fill="none" '
        f'stroke="black" stroke-width="1.5" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f"</svg>"
    )


def main():
    # Read GPX filename from the first command-line argument
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        gpx = gpxpy.parse(f)

    # Extract longitude and latitude from all track points
    gps_points = [(point.longitude, point.latitude) for track in gpx.tracks for segment in track.segments for point in segment.points]

    if not gps_points:
        sys.exit("No track points found in GPX file")

    # Normalize coordinates into a 100x100 viewBox
    min_x = min(x for x, y in gps_points)
    max_x = max(x for x, y in gps_points)
    min_y = min(y for x, y in gps_points)
    max_y = max(y for x, y in gps_points)

    span = max(max_x - min_x, max_y - min_y) or 1

    points = [
        (
            (x - min_x) / span * 100,
            100 - (y - min_y) / span * 100,
        )
        for x, y in gps_points
    ]

    print(breadcrumb_svg(points))


if __name__ == "__main__":
    main()
