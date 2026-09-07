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

NO_SKIP_ENV = os.getenv("NO_SKIP")
skip = []
if NO_SKIP_ENV is None or NO_SKIP_ENV == "digits"[:len(NO_SKIP_ENV)]:
    skip = [
        "file_creator_mesgs", "activity_mesgs", "timestamp_correlation_mesgs",
        "device_info_mesgs", "device_settings_mesgs", "user_profile_mesgs",
        "sport_mesgs", "training_settings_mesgs", "zones_target_mesgs",
        "training_file_mesgs"
    ]


for message in messages:
    if len(skip) == 0 or (not message.isdigit() and message not in skip):
        print(f"{message}:")
        pprint.pprint(messages[message])
        print("-" * 100)

for message in messages:
    if len(skip) == 0 or (not message.isdigit() and message not in skip):
        key = messages[message]
        print(f"{message}: {len(key)} ({type(key)})")
        print("-" * 100)
