# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

## how to build

- enter into repository top level directory, and execute the following commands from there
- use `direnv` or run `source .envrc` manually to automatically initialize venv 

## tools used

- `pyright` and `ruff` are used as lsp and formatter respectively

## TODO

- api+parse `activity` 
   - derive total distance, time_range, ...
   - add checks, where possible. (only on times and distance)
- add integrity checks for time_ranges on `ActivityPayload`
    - add `time_range` method that derives it from the session
- use `all_key_subkeys` branch and compute difference in subkeys between session and laps, 
  and use it to see what i am missing in laps/sessions
- monitoring now seem to properly report all?
- rename/add:
    - high/low intensity min to moderate/vigorous activity minutes
    - floors up -> ascent, add descent
    - added distance back
