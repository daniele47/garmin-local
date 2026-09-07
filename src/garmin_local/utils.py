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
def pick(dictionary, keys, allow_none_fields=False):
    if allow_none_fields:
        return {key: dictionary.get(key) for key in keys}
    else:
        return {key: dictionary[key] for key in keys}


def pick_list(dictionaries, keys, allow_none_fields=False, allow_none_dict=False, filter_func=None):
    if allow_none_dict and dictionaries is None:
        return []
    if filter_func is None:
        return [pick(d, keys, allow_none_fields) for d in dictionaries]
    return [pick(d, keys, allow_none_fields) for d in dictionaries if filter_func(d)]


# TIME METHODS #
def reconstruct_timestamp(last_full_ts, timestamp_16):
    next = (last_full_ts & 0xFFFF_0000) + (timestamp_16 & 0xFFFF)
    if last_full_ts > next:
        next += 0x1_0000
    return next
