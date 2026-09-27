# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### TODO

- add `Course` and `Location` parsers, and eventually try to write a serializer bypassing garmin fit sdk, and directly writing the binary for the `Location` fit file
- derive more stats and info in `gpx` -> `activity` converter
    - actually put in a shared place `derive` method that currently are only in garmin activity parser to reuse it
- add `split_summary_mesgs` to activities (it's tied to splits aka only useful in runs):
    SPLIT_STATS: `split_type`, `total_distance`, `total_timer_time`, `avg_speed`, `max_speed`, `avg_heart_rate`, `max_heart_rate`
    - NOTE: add SPLIT_STATS also for individual splits!!


CLI vs GUI:
- make GUI only visualize data, and only GUI has access to internet
- cli only to manage data and with no internet access required
