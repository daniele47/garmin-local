#!/bin/env python

import garmin_local.utils as utils
import garmin_local.parsers as parsers
from pprint import pprint
from pathlib import Path
import sys

if len(sys.argv) == 2:
    path = sys.argv[1]
    i = parsers.parse_fit_file_into_dict(path)
    pprint(i)
    sys.exit(0)

utils.init_logging()

path = Path("~/Desktop/2026-08-29-18-36-03.fit").expanduser()
path_m = Path("~/Desktop/watch/Monitor/M9600000.FIT").expanduser()
path_s = Path("~/Desktop/watch/Sleep/G96A3446.fit").expanduser()
path_h = Path("~/Desktop/watch/HRVStatus/G96A3444.fit").expanduser()
i = parsers.parse_fit_file_into_dict(path)
pprint(i)
print("#"*80)
i = parsers.parse_fit_file_into_dict(path_m)
pprint(i)
print("#"*80)
i = parsers.parse_fit_file_into_dict(path_s)
pprint(i)
print("#"*80)
i = parsers.parse_fit_file_into_dict(path_h)
pprint(i)
