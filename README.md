# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- used only python venv and python modules system to build everything
- `pyright` and `ruff` are used as lsp and formatter respectively
- `pytest` used for tests

### run gui visualizer

- execute `OPEN= ./www.sh` to launch a web browser gui
- NOTE: put device data in `/device_data` directory, so the symlink at `/gui/data` works automagically, and so code and data can be kept in one place!

### dependencies, libraries and online resources

- see `pyproject.toml` for a list of python dependencies
- see `html/vendor/package.json` for a list of js dependencies
- python uses reverse-geocoder to compute cities from coordinates, and `data/rg_cities1000.csv.gz` is downloaded from `https://github.com/thampiman/reverse-geocoder`
- html server uses openstreetmap to download map tiles

### useful links

- Leaflet tile providers:
    - [View examples](https://leaflet-extras.github.io/leaflet-providers/preview)
    - [See how to use them](https://github.com/leaflet-extras/leaflet-providers/blob/master/leaflet-providers.js)
    
