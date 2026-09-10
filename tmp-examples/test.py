#!/bin/env python

import sys
import os
import pprint
import garmin_local.utils as utils
import garmin_local.parsers as parsers

utils.init_logging()


for filename in sys.argv[1:]:
    if not os.path.isfile(filename):
        print(f"'{filename}' is not a file!")
        continue
    else:
        print(f"File {filename}:")

    stream = parsers.parse_fit_file_into_stream(filename)
    raw_dict = parsers.parse_fit_stream_into_raw_dict(stream)

    ONLY_ENV = os.getenv("ONLY")
    only = []
    SKIP_ENV = os.getenv("SKIP")
    skip = []
    skip_digits = False
    if ONLY_ENV is not None:
        only = [x.strip() for x in ONLY_ENV.split(",")]
    if SKIP_ENV is not None:
        skip = [x.strip() for x in SKIP_ENV.split(",")]
        if "digits" in skip:
            skip.remove("digits")
            skip_digits = True

    if os.getenv("NO_DICT") is None:
        fit_dict = parsers.parse_fit_raw_dict_into_dict(raw_dict)
        pprint.pprint(fit_dict)
        if len(fit_dict) > 0:
            print("-" * 100 + "\n")

    if os.getenv("NO_RAWDICT") is None:
        count = 0
        for message in raw_dict:
            if not len(only) == 0 and message not in only:
                continue
            if (skip_digits and message.isdigit()) or (message in skip):
                continue
            count += 1
            print(f"{message}:")
            pprint.pprint(raw_dict[message])
            print("\n")
        if count > 0:
            print("-" * 100 + "\n")

        for message in raw_dict:
            if not len(only) == 0 and message not in only:
                continue
            if (skip_digits and message.isdigit()) or (message in skip):
                continue
            key = raw_dict[message]
            print(f"{message}: {len(key)} ({type(key)})")
    print("\n" + "#" * 100 + "\n")
