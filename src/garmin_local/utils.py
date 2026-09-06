import logging
import os


# COORDINATES CONVERSION #
def semicircles_to_degrees(semicircle: int):
    assert isinstance(semicircle, int)
    return semicircle * (180 / 2**31)


def degrees_to_semicircles(degrees):
    assert isinstance(degrees, float)
    return int(round(degrees / (180 / 2**31)))


# INITIALIZE LOGGING #
def init_logging():
    log_level = os.getenv("LOG_LEVEL", "WARNING").upper()

    logging.basicConfig(
        level=getattr(logging, log_level, logging.WARNING),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


# PICK FIELDS FROM A DICTIONARY #
def pick(dictionary, keys):
    return {key: dictionary[key] for key in keys}
