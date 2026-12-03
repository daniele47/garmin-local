# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### run gui visualizer

- execute `uv run gui`
- NOTE: put device data in `/device_data` directory, so the symlink at `/gui/data` works automagically, and so code and data can be kept in one place!

## IDEAS

- [HARD] activity renderer into a map + charts
