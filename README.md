# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- used only python venv and python modules system to build everything
- `pyright` and `ruff` are used as lsp and formatter respectively
- `pytest` used for tests

### run gui visualizer

- execute `OPEN= ./www.sh` to launch a web browser gui
- NOTE: put device data in `/device_data` directory, so the symlink at `/gui/data` works automagically, and so code and data can be kept in one place!

## IDEAS

- [HARD] activity renderer into a map + charts
