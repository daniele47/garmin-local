# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### TODO

- check monitoring parsing, especially steps and calories might be slightly wrong?
    - maybe should parse also the last monitoring messages?
- add a `.derive()` method for the ActivityPayload api, which derives EVERYTHING it possible can with the little data it has
- add `Course` and `Location` parsers, and eventually try to write a serializer bypassing garmin fit sdk, and directly writing the binary for the `Location` fit file

CLI vs GUI:
- make GUI only visualize data, and only GUI has access to internet
- cli only to manage data and with no internet access required
