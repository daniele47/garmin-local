# COORDINATES CONVERSION #
def semicircles_to_degrees(semicircle: int) -> float:
    return semicircle * 180 / 2**31


def degrees_to_semicircles(degrees: float) -> int:
    return round(degrees * (2**31) / 180)
