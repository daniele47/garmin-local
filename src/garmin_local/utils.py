# COORDINATES CONVERSION #


def semicircles_to_degrees(semicircle: int):
    assert isinstance(semicircle, int), "Semicircle must be int"
    return semicircle * (180 / 2**31)


def degrees_to_semicircles(degrees):
    assert isinstance(degrees, float), "Degrees must be float"
    return int(round(degrees / (180 / 2**31)))
