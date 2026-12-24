import logging
from inspect import isfunction, ismethod
from typing import Any

_LOG = logging.getLogger(__name__)


# more lax eq check, that allows int == floats
def _same_value(a, b) -> bool:
    if type(a) is type(b):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        return a == b
    return False


def insert_with_crash_on_conflict(dictionary: dict, key: Any, value: Any, on_conflict=None) -> dict:
    assert dictionary is not None and key is not None
    if key in dictionary:
        old_value = dictionary[key]
        if not _same_value(old_value, value):
            if on_conflict is None:
                raise ValueError(f"Conflicting values in dictionary for key '{key}': (old value) '{old_value}', (new value) {value}")
            else:
                new_value = on_conflict(old_value, value)
                _LOG.warning(
                    f"Conflicting values in dictionary for key '{key}': (old value) '{old_value}', (new value) {value}. resolving via on_conflict -> {new_value}"
                )
                value = new_value
    dictionary[key] = value
    return dictionary


def call_field_or_method(obj, attr_name):
    attr = getattr(obj, attr_name)
    if ismethod(attr) or isfunction(attr):
        return attr()
    return attr
