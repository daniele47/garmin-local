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
    pts = " ".join(f"{x * scale + off_x:.2f},{y * scale + off_y:.2f}" for x, y in sample_equidistant(coords, points))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f'<polyline points="{pts}" fill="none" stroke="black" '
        'stroke-width="0.5" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    )
