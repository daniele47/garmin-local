# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### TODO

- [MISSING] distance parsing in `monitoring`
- [FIX] step parsing might be kinda wrong
- add a `.derive()` method for the ActivityPayload api, which derives EVERYTHING it possible can with the little data it has
- add serializers for `activity` and `course` API
- add a method to compute `altitude` from `coordinates`, so gpx files without altitudes can be completed
- add a filetype guesser for cli `parse` (so `--type` can be optional!)
- replace `sys.stderr.write` with logging + verbose flag?

NOTE: think if to split code that requires internet for privacy + utility (not always we can have an internet connection)
NOTE: make GUI only visualize data! all else do it via cli and yolo!
