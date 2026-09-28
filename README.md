# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### TODO

- add `Course` and `Location` parsers, and eventually try to write a serializer bypassing garmin fit sdk, and directly writing the binary for the `Location` fit file
- decide if to add `Activity` and `Course` serializers
- add opentracks serializer and test for it
- [FIX] opentrack parser does not properly convert units (km into meters and so on)
- [FIX] split parser returns bad data that causes validation to fail
