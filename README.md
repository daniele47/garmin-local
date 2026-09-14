# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

## how to build

- enter into repository top level directory, and execute the following commands from there
- use `direnv` or run `source .envrc` manually to automatically initialize venv 

## tools used

- `pyright` and `ruff` are used as lsp and formatter respectively

## TODO

- parse `activity` (sessions only for now)
- add integrity checks on `ActivityPayload`
- add an enum in fit raw parser to get the fit file type
- allow list inputs in wellness and monitoring parsers
