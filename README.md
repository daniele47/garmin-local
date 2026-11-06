# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### run gui visualizer

- execute `uv run gui`
- NOTE: link monthly data to `./gui/data` otherwise the gui won't see any data!

## IDEAS

- NOTE: keep EVERYTHING in monthly views (otherwise costs might easily explode)
    - remove `all_activities`, just have monthly (and compute extras there!)

special handling:
    - add some tabular data:
        - `sleep` and `hrv` 
        - `steps`, `floors up/down`, `intensity minutes`, `calories`
        - `activities` (allow clicking each to view in details)
    - `activity` (NOTE: for maps, allow toggling the tiles, to see path/heat map better)
        - single activity visualization with maps and all sort of stats and graphs
        - list of ALL `activities` -> when parsing store needed stats about each activity into a global `activity.json.gz` file
            - basic stats (type, duration/moving duration, speed/moving speed, distance, ...)
            - aggregated stats for periods (distance, records,...)
            - name them based on city of origin for easier discovery
            - [HARD] heat map for cycling/running/walking/hiking and all togheter?
    - [HARD] `timeline` with everything at once! (yes, i am this insane!)
        - activities and sleep should just be colored bars at the bottom or smt
