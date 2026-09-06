#!/bin/env python

import garmin_local.parsers as parsers
from pprint import pprint
from pathlib import Path

path = Path("~/Desktop/2026-08-29-18-36-03.fit").expanduser()
i = parsers.parse_fit_file_into_dict(path)
pprint(i)
