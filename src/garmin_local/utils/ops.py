from typing import Any

from pydantic import validate_call


@validate_call(validate_return=True)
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
