# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### run gui visualizer

- execute `uv run gl visualize`
- NOTE: link monthly data to `./gui/data` otherwise the gui won't see any data!

## IDEAS

- Use a very simple html static server as GUI visualizer
    - use `Map Libre JS` to render activity maps
    - use `uPlot` to render graphs
    - NOTE: download all libs locally, such as to limit net requests as much as possible
