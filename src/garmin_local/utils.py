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
def __pick(dictionary, keys, allow_none_fields=False, rename_mapping=None):
    rename_mapping = rename_mapping or {}
    if allow_none_fields:
        return {rename_mapping.get(key, key): dictionary.get(key) for key in keys}
    else:
        return {rename_mapping.get(key, key): dictionary[key] for key in keys}


def __skipped(dictionary, keys):
    if isinstance(dictionary, dict):
        return {key for key in dictionary if key not in keys}
    elif isinstance(dictionary, list):
        acc_skipped = set()
        for item in dictionary:
            acc_skipped.update(__skipped(item, keys))
        return acc_skipped


def pick(dictionaries, keys, allow_none_fields=False, allow_none_dict=False, filter_func=None, rename_mapping=None):
    if dictionaries is None:
        if allow_none_dict:
            return []
        else:
            raise ValueError("Invalid None dictionaries")
    skipped = __skipped(dictionaries, keys)
    logging.debug(f"Taken keys: '{keys}'. Skipped keys: '{skipped}'")
    if rename_mapping is not None:
        logging.debug(f"Renaming fields: '{rename_mapping}'")
    if isinstance(dictionaries, dict):
        return __pick(dictionaries, keys, allow_none_fields=allow_none_fields)
    elif isinstance(dictionaries, list):
        if filter_func is None:
            return [__pick(d, keys, allow_none_fields, rename_mapping) for d in dictionaries]
        return [__pick(d, keys, allow_none_fields, rename_mapping) for d in dictionaries if filter_func(d)]


# TIME METHODS #
def reconstruct_timestamp(last_full_ts, timestamp_16):
    next = (last_full_ts & 0xFFFF_0000) + (timestamp_16 & 0xFFFF)
    if last_full_ts > next:
        next += 0x1_0000
    return next
