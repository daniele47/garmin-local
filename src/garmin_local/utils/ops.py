from inspect import isfunction, ismethod
from typing import Any


def insert_with_crash_on_conflict(dictionary: dict, key: Any, value: Any) -> dict:
    assert dictionary is not None and key is not None
    if key in dictionary:
        old_value = dictionary[key]
        old_type = type(old_value)
        new_type = type(value)
        if type(old_value) is not type(value):
            raise ValueError(f"Conflicting value types in dictionary for key '{key}': (old type) '{old_type}', (new type) {new_type}")
        if old_value != value:
            raise ValueError(f"Conflicting values in dictionary for key '{key}': (old value) '{old_value}', (new value) {value}")
    dictionary[key] = value
    return dictionary


def call_field_or_method(obj, attr_name):
    attr = getattr(obj, attr_name)
    if ismethod(attr) or isfunction(attr):
        return attr()
    return attr
