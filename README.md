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
- rewrite parse wellness to accept ALL formats (activity, hrv, sleep, monitoring AND ALSO the respective invididual json files OR the complessive wellness json file)
