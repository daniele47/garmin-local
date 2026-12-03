# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### run gui visualizer

- execute `uv run gui`
- NOTE: put device data in `/device_data` directory, so the symlink at `/gui/data` works automagically, and so code and data can be kept in one place!

## IDEAS

- add shortcuts (<-,->,d,t for monthly tables, <-,-> for global tables to go to next/prev page?)
- add a selected legends tracking system for each cat/subcat and do the store in memory and cookie trick (load from memory,then cookie fallback)
- try to see if tabulator tables have footers with computed avg, sum, ...
- [HARD] activity renderer into a map + charts
