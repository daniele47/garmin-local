#!/bin/env python

import garmin_local.parsers as parsers
from pprint import pprint

i = parsers.parse_fit_file_into_dict("/home/daniele/Desktop/2026-08-29-18-36-03.fit")
pprint(i)
