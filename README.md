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

- [Map provider examples](https://leaflet-extras.github.io/leaflet-providers/preview)

## TODO

- add markers: sessions, laps, every 1km, pauses, stopped
- add range selector:
    - point X to point Y
    - distance X to distance Y (in meters)
    - lap X to lap Y 
    - session X to session Y
