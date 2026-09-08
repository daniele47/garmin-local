#!/bin/env python

import sys
import os
import pprint
import garmin_local.utils as utils
import garmin_local.parsers as parsers

utils.init_logging()

if len(sys.argv) < 2:
    print("Usage: ./test.py <filename>")
    sys.exit(1)

filename = sys.argv[1]

if not os.path.isfile(filename):
    print(f"'{filename}' is not a file!")
    sys.exit(1)

stream = parsers.parse_fit_file_into_stream(filename)
raw_dict = parsers.parse_fit_stream_into_raw_dict(stream)
fit_dict = parsers.parse_fit_raw_dict_into_dict(raw_dict)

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


def message_iter(messages, skip, skip_digits):
    for message in messages:
        print(f"{message}:")
        pprint.pprint(messages[message])
        print("-" * 100)


pprint.pprint(fit_dict)
print(f"{"-" * 100 + "\n"}" * 3, end="")

for message in raw_dict:
    if not len(only) == 0 and message not in only:
        continue
    if (skip_digits and message.isdigit()) or (message in skip):
        continue
    print(f"{message}:")
    pprint.pprint(raw_dict[message])
    print("-" * 100)
print(f"{"-" * 100 + "\n"}" * 2, end="")

for message in raw_dict:
    if not len(only) == 0 and message not in only:
        continue
    if (skip_digits and message.isdigit()) or (message in skip):
        continue
    key = raw_dict[message]
    print(f"{message}: {len(key)} ({type(key)})")
    print("-" * 100)
print(f"{"-" * 100 + "\n"}" * 2, end="")
