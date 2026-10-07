# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### compile binaries

```python
export APP=
uv run pyinstaller --onefile --name gl --clean ./build_scripts/$APP.py
```

## IDEAS

- Add a command to get `time_range` of a wellness json file (it parses it and find earliest and latest datetime, and write timerange as json to stdout)
    - [x] add method to get time range for all payloads
- Add a way to cumulatively add parsed wellness json into monthly wellness json 
    - Note: give months an extra early and late day so timezones all work + avoid hard cutting aka split based on original files ONLY
    - This means FILES CAN BE DUPLICATED INTO 2 consecutive months!
    - Also: ONLY PARSE already completed months based on current time (with a flag to create also the current month) -> this avoid git versioning storage spike
    - do this togheter with `backup parser`, cumulated parsed json, and work on monthly aggregates every 250 parsed json files (to avoid RAM implosion if i parse years of data at once!)

- Use a very simple html static server as GUI visualizer
    - use `Map Libre JS` to render activity maps
