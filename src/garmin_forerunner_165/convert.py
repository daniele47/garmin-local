# COORDINATES CONVERSION #

def semicircle_to_degrees(semicircle):
    assert isinstance(semicircle, int), \
        f"Semicircle must be int, got {type(semicircle)}"
    return semicircle * (180 / 2**31)


def degrees_to_semicircle(degrees):
    assert isinstance(degrees, float), \
        f"Degrees must be float, got {type(degrees)}"
    return int(round(degrees / (180 / 2**31)))
