from math import atan2, cos, radians, sin, sqrt

from ..api.shared.values import Latitude, Longitude, Meters


# LOCATION COMPUTATIONS #
def compute_coords_distance(lat1: Latitude, long1: Longitude, lat2: Latitude, long2: Longitude, radius: Meters = 6_371_000.0) -> Meters:
    lat1, lat2 = radians(lat1), radians(lat2)
    dlat = lat2 - lat1
    dlong = radians(long2 - long1)
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlong / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return radius * c


# equidistant sampling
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


# coordinates into svg breadcumb
# NOTE: coords needs to be list[list[Longitude, Latitude]]
def coords_into_svg_breadcumb(coords: list, points=100):
    if not coords:
        return '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"></svg>'

    # stable marker radius; reserve this much space on every side so the
    # start/end circles never get clipped by the viewport edge
    R = 3
    MARGIN = R

    # normalize raw coords so the longer axis spans exactly 0..100, shorter axis
    # is proportionally smaller and centered (single shared span = no distortion)
    min_x = min(x for x, y in coords)
    max_x = max(x for x, y in coords)
    min_y = min(y for x, y in coords)
    max_y = max(y for x, y in coords)
    span = max(max_x - min_x, max_y - min_y) or 1

    norm = [
        (
            (x - min_x) / span * 100 + (100 - (max_x - min_x) / span * 100) / 2,
            (y - min_y) / span * 100 + (100 - (max_y - min_y) / span * 100) / 2,
        )
        for x, y in coords
    ]

    # y-flip (SVG y grows downward, lat grows upward), then sample
    flipped = [(x, 100 - y) for x, y in norm]
    sampled = sample_equidistant(flipped, points)

    # remap the 0..100 square into the inner box (100-2M) x (100-2M),
    # keeping a single shared scale factor so there's no distortion.
    # The viewport is always 100x100; we just inset the content.
    inner = 100 - 2 * MARGIN
    scale = inner / 100
    off = MARGIN + (inner - 100 * scale) / 2  # == MARGIN, kept explicit for clarity

    def to_px(p):
        return p[0] * scale + off, p[1] * scale + off

    pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in (to_px(p) for p in sampled))

    # start / end markers use raw (unsampled) endpoints so they're exact
    start_x, start_y = to_px(flipped[0])
    end_x, end_y = to_px(flipped[-1])

    return (
        f'<svg class="svg-breadcumb" xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">'
        f'<polyline class="svg-breadcumb-points" points="{pts}" fill="none" stroke="black" stroke-width="0.5" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle class="svg-breadcumb-start-point" cx="{start_x:.2f}" cy="{start_y:.2f}" r="{R}" fill="#22c55e" stroke="black" stroke-width="0.5"/>'
        f'<circle class="svg-breadcumb-end-point" cx="{end_x:.2f}" cy="{end_y:.2f}" r="{R}" fill="#ef4444" stroke="black" stroke-width="0.5"/>'
        "</svg>"
    )
