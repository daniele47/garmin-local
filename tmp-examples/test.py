#!/bin/env python

import sys
import os
from garmin_fit_sdk import Decoder, Stream
import pprint

if len(sys.argv) < 2:
    print("Usage: ./test.py <filename>")
    sys.exit(1)

filename = sys.argv[1]

if not os.path.isfile(filename):
    print(f"'{filename}' is not a file!")
    sys.exit(1)

stream = Stream.from_file(filename)
decoder = Decoder(stream)
messages, errors = decoder.read()

if len(errors) != 0:
    print("errors: ")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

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


for message in messages:
    if not len(only) == 0 and message not in only:
        continue
    if (skip_digits and message.isdigit()) or (message in skip):
        continue
    print(f"{message}:")
    pprint.pprint(messages[message])
    print("-" * 100)

for message in messages:
    if not len(only) == 0 and message not in only:
        continue
    if (skip_digits and message.isdigit()) or (message in skip):
        continue
    key = messages[message]
    print(f"{message}: {len(key)} ({type(key)})")
    print("-" * 100)
