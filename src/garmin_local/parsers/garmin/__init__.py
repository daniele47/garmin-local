from typing import TypeAlias

from garmin_fit_sdk import Decoder, Stream

FitInput: TypeAlias = str | Stream | dict


def parse_garmin_fit_into_raw_dict(fit_input: FitInput) -> dict:
    if isinstance(fit_input, dict):
        return fit_input
    if isinstance(fit_input, str):
        fit_input = Stream.from_file(fit_input)
    decoder = Decoder(fit_input)
    messages, errors = decoder.read()
    if errors:
        raise ValueError(f"Fit parsing errors: {errors}")
    return messages
