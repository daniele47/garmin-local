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

- rename all occurencies of `elevation` into `altitude` for coherence

- add methods to derive missing fields that can be derived?
    - or at least in garmin parser derive session min/max elevation from laps
- add serializers for `activity` and `course` API
- add a method to compute `elevation` from `coordinates`, so gpx files without elevations can be completed

NOTE: think if to split code that requires internet for privacy + utility (not always we can have an internet connection)

- IDEA: 
    - have api NOT DERIVE ANYTHING. either parsed, or doesn't store things
    - provide method to fill in all derivable info inside an alreaddy validated activity (split those that can be derived offline, form those online (such as coords -> elevation))
