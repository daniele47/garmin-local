# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

## how to build

- use `direnv` or run `source .envrc` manually to automatically initialize venv 

## how to test

- execute `pip install --group dev -e` to download all development time dependencies
- execute `pytest` to run all tests

### tools used

- `pyright` and `ruff` are used as lsp and formatter respectively

### TODO

- [MISSING] distance parsing in `monitoring`
- add a `.derive()` method for the ActivityPayload api, which derives EVERYTHING it possible can with the little data it has
- add serializers for `activity` and `course` API
- add a method to compute `altitude` from `coordinates`, so gpx files without altitudes can be completed

NOTE: think if to split code that requires internet for privacy + utility (not always we can have an internet connection)
