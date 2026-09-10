from pydantic import validate_call


# COORDINATES CONVERSION #
@validate_call(validate_return=True)
def semicircles_to_degrees(semicircle: int) -> float:
    return semicircle * 180 / 2**31


@validate_call(validate_return=True)
def degrees_to_semicircles(degrees: float) -> int:
    return int(round(degrees * (2**31) / 180))
