# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

### tools used

- use `uv` to run and test
- `pyright` and `ruff` are used as lsp and formatter respectively

### TODO

- [MISSING] distance parsing in `monitoring`
- [FIX] monitoring parsing maybe should parse also the last activity messages?
- add a `.derive()` method for the ActivityPayload api, which derives EVERYTHING it possible can with the little data it has
    - call the `.derive()` method in the activity or wellness validator itself? (so activity are always full of data?) idk
- add serializers for `activity` API
- cleanup `cli` methods, as they are currently kinda meh

NOTE: think if to split code that requires internet for privacy + utility (not always we can have an internet connection)
NOTE: make GUI only visualize data! all else do it via cli and yolo!
