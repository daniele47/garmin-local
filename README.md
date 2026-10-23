# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### run gui visualizer

- execute `uv run gl visualize`
- NOTE: link monthly data to `./gui/data` otherwise the gui won't see any data!

## IDEAS

- [ ] renamed everything `monthly` related into `aggregated`/`stats`/... instead (i will have monthly data, BUT also all other useful view on my data!)
- [ ] add `all_activities.json.gz` file with stats from ALL activities ever!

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
