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
- [x] rewrite parse wellness to accept ALL formats (activity, hrv, sleep, monitoring AND ALSO the respective invididual json files OR the complessive wellness json file)
    - add an option to `derive_missing` (currently this applies only to activity files. just warn if the flag is used on an invalid file, but don't error)
- add a `parse wellness` command that accepts multiple files OF ALL KIND and accumulates them into a single json stream (and send it to stdout, or to a --output-file)
- add a `backup query` command that cumulates all parsed json files into one json stream, and can apply basic filtering:
    - `--from`, `--to` to specify time range to filter for
    - `--type` to specify `activity`, `monitoring`, ... (or multiple of them. DEFAULT=all of them)
    - allow input from stdin or allow specifying a directory or files (decide how)
