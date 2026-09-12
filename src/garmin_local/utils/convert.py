# COORDINATES CONVERSION #
def semicircles_to_degrees(semicircle: int) -> float:
    return semicircle * 180 / 2**31


def degrees_to_semicircles(degrees: float) -> int:
    return round(degrees * (2**31) / 180)


# TOTAL INTENSE MINUTES #
def total_intensity_min(low: int, high: int) -> int:
    return low + 2 * high
