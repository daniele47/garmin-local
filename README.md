# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### run gui visualizer

- execute `uv run gl visualize`
- NOTE: link monthly data to `./gui/data` otherwise the gui won't see any data!

## IDEAS

- add `parse-file` command to parse EVERYTHING possible into a json
- add course api + course parser + course test
- add gpx <---> course converters + converter tests
- add a command to create course fit files from gpx files
    - NOTE: waypoints need to be alligned to closest segment on the path (not points, SEGMENT!)

- Use a very simple html static server as GUI visualizer
    - use `Map Libre JS` to render activity maps
    - use `uPlot` to render graphs
    - NOTE: download all libs locally, such as to limit net requests as much as possible

- NOTE: DIRECTLY STORE PARSED AND CLEARED UP DATA! send to gc raw json!
    - easy for timestamp data, slightly harder for time_ranged data!

graphs spacing:
    - 1 minute: `heart_rate`, `respiration_rate`, `oxygen_saturation`, `stress_level`, `body_battery`
    - 2 minutes: `altitude`
    - whenever: `current_day_resting_heart_rate`, `total_resting_heart_rate`
    - whenever + cumulative: `floors_up`, `floors_down`, `steps`, `calories`, `moderate_activity_minutes`, `vigorous_activity_minutes`

special handling:
    - [HARD] `timeline` with everything at once! (yes, i am this insane!)
        - activities and sleep should just be colored bars at the bottom or smt
    - `sleep`, `hrv` (overlap days, idk how to handle them really)
    - `activity` (NOTE: for maps, allow toggling the tiles, to see path/heat map better)
        - single activity visualization with maps and all sort of stats and graphs
        - list of ALL `activities` (cumulate them as you parse monthly json and cache them)
            - basic stats (type, duration/moving duration, speed/moving speed, distance, ...)
            - aggregated stats for periods (distance, records,...)
            - name them based on city of origin for easier discovery
            - [HARD] heat map for cycling/running/walking/hiking and all togheter?
