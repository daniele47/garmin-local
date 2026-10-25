import sys
from pathlib import Path

import gpxpy


def sample_equidistant(items: list, count: int) -> list:
    n = len(items)
    if count >= n:
        return list(items)
    if count <= 0:
        return []
    if count == 1:
        return [items[0]]

    # indexes from 0..n-1 mapped evenly across count slots, ends inclusive
    indexes = [round(i * (n - 1) / (count - 1)) for i in range(count)]
    return [items[i] for i in indexes]


def coords_into_svg_breadcumb(coords: list, points=100, width=100, height=100):
    if not coords:
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"></svg>'

    # coords are normalized into 0..100 on both axes (from main()), but that already
    # used a single shared `span`, so proportions are preserved. Remap that 100x100
    # square into a width x height box using ONE scale factor = min(width, height)/100,
    # centered, so 1px horizontal == 1px vertical in real-world terms.
    scale = min(width, height) / 100
    off_x = (width - 100 * scale) / 2
    off_y = (height - 100 * scale) / 2

    pts = " ".join(f"{x * scale + off_x:.2f},{y * scale + off_y:.2f}" for x, y in coords)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f'<polyline points="{pts}" fill="none" stroke="black" '
        'stroke-width="0.5" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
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

    Path("/tmp/test.svg").write_text(coords_into_svg_breadcumb(sample_equidistant(points, 100), width=500))


if __name__ == "__main__":
    main()
