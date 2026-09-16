# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

## how to build

- enter into repository top level directory, and execute the following commands from there
- use `direnv` or run `source .envrc` manually to automatically initialize venv 
- execute `pip install --group dev -e` to download all development time dependencies

## tools used

- `pyright` and `ruff` are used as lsp and formatter respectively

## TODO

- MISSING: 
    - distance parsing in `monitoring`

- api+parse `activity` 
   - derive total distance, time_range, ...
   - add checks, where possible. (only on times and distance)
    - add method to derive moving time from timer time - track points with speed = 0
- add methods to derive missing fields that can be derived?
    - or at least in garmin parser derive session min/max elevation from laps
- add tests for parsers
