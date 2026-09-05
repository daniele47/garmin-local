#!/bin/env python

import sys
import os
from garmin_fit_sdk import Decoder, Stream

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

for message in messages:
    print(f"{message}:")
    print(messages[message])
    print("-" * 100)
