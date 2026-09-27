from math import atan2, cos, radians, sin, sqrt

from garmin_local.api.shared.values import Latitude, Longitude, Meters


# LOCATION COMPUTATIONS #
def compute_coords_distance(lat1: Latitude, long1: Longitude, lat2: Latitude, long2: Longitude, radius: Meters = 6_371_000.0) -> Meters:
    lat1, lat2 = radians(lat1), radians(lat2)
    dlat = lat2 - lat1
    dlong = radians(long2 - long1)
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlong / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return radius * c
