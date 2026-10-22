# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### run gui visualizer

- execute `uv run gl visualize`
- NOTE: link monthly data to `./gui/data` otherwise the gui won't see any data!

## IDEAS

- [ ] add a 'daily'/'weekly'/'delta' indicator to `processData` such that it handles it based on the data type (otherwise max/min/avg are broken for daily/weekly data)
- [ ] make `backup-parse` use a json file to track what 
- [ ] when parsing files create a `activity.json.gz` with ALL ACTIVITIES ever, with the most basic info (distance, time, type,...) ONLY

- Use a very simple html static server as GUI visualizer
    - use `Map Libre JS` to render activity maps (or `leaflet` i still have to decide!)
    - use `Echarts` to render graphs
    - NOTE: download all libs locally, such as to limit net requests as much as possible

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
        - list of ALL `activities` -> when parsing store needed stats about each activity into a global `activity.json.gz` file
            - basic stats (type, duration/moving duration, speed/moving speed, distance, ...)
            - aggregated stats for periods (distance, records,...)
            - name them based on city of origin for easier discovery
            - [HARD] heat map for cycling/running/walking/hiking and all togheter?
