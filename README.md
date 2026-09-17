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

- MISSING: 
    - distance parsing in `monitoring`

- add methods to derive missing fields that can be derived?
    - or at least in garmin parser derive session min/max altitude from laps
- add serializers for `activity` and `course` API
- add a method to compute `altitude` from `coordinates`, so gpx files without altitudes can be completed
- add a `EmptyPayloadError` for when parsed data isn't invalid, but just lacking data (aka, file should be ignored, instead of crashing the program)

NOTE: think if to split code that requires internet for privacy + utility (not always we can have an internet connection)

- IDEA: 
    - have api NOT DERIVE ANYTHING. either parsed, or doesn't store things
    - provide method to fill in all derivable info inside an alreaddy validated activity (split those that can be derived offline, form those online (such as coords -> altitude))
    - split into GUI and CLI:
        - GUI is mostly for displaying graphs and activities (and has access to the internet. or maybe make it a toggleable button so gui can partially work without internet)
            - consider using QML?
        - CLI by default is fully offline, with a `--allow-net-requests` to allow access to the internet, for operations like rendering a map, or getting elevations from coords
        
