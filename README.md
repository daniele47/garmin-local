# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

## how to build

- enter into repository top level directory, and execute the following commands from there
- use `direnv` or run `source .envrc` manually to automatically initialize venv 

## tools used

- `pyright` and `ruff` are used as lsp and formatter respectively

## TODO

- refactor garmin parsers code:
    - `__init__.py` should contain only ultra generalized fit parsers for conversion steps (1: fit file) -> (2: fit stream) -> (3: raw dict)
    - each submodule has its own parser from a `raw_dict` into a properly parsed dict to be validate
        - provide for each a `validate=True` field to choose between retunr a dict or a proper payload api
        - `WellnessPayload` (and maybe `MonitoringPayload` too) should allow a single raw dict, or many of them, so it can take care of parsing them all and validate at once)
        - add an enum of all parsable gamrin fit file types, and add a function in `__init__.py` that takes a raw_dict/file/stream and returns that type, maybe also parse alongside getting the type?
- parse `activity` (sessions only for now)
