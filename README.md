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

- Use a very simple html static server as GUI visualizer
    - use `Map Libre JS` to render activity maps
- make progress in `parse-wellness` and `backup-update` show both current idx and total as `($i/$count)`
- add a `backup query` command that cumulates all parsed json files into one json stream, and can apply basic filtering:
    - `--from`, `--to` to specify time range to filter for
    - `--type` to specify `activity`, `monitoring`, ... (or multiple of them. DEFAULT=all of them)
    - allow input from stdin or allow specifying a directory or files (decide how)
