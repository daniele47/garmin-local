# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### TODO

- [MISSING] distance parsing in `monitoring`
- [FIX] monitoring parsing maybe should parse also the last activity messages?
- add a `.derive()` method for the ActivityPayload api, which derives EVERYTHING it possible can with the little data it has
- [FIX] fix tests, and remove `gpx -> activity` conversion (or make it require to specify a sport for it)
- add `Course` and `Location` parsers, and eventually try to write a serializer bypassing garmin fit sdk, and directly writing the binary for the `Location` fit file

CLI vs GUI:
- make GUI only visualize data, and only GUI has access to internet
- cli only to manage data and with no internet access required
