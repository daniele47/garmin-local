import logging
from os import getenv
from pathlib import Path
from pprint import pprint

from ..api.fit.wellness import WellnessPayload, merge_wellness_payloads
from ..parsers.garmin import parse_garmin_fit_into_raw_dict
from ..parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness
from .utils import JSON_INDENT, json_handler

_LOG = logging.getLogger(__name__)


def dump_raw(args):
    ONLY_ENV = getenv("ONLY")
    SKIP_ENV = getenv("SKIP")
    only = []
    skip = []
    skip_digits = False
    if ONLY_ENV is not None:
        only = [x.strip() for x in ONLY_ENV.split(",")]
    if SKIP_ENV is not None:
        skip = [x.strip() for x in SKIP_ENV.split(",")]
        if "digits" in skip:
            skip.remove("digits")
            skip_digits = True

    for i in args.filename:
        raw_dict = parse_garmin_fit_into_raw_dict(Path(i))

        print(i)

        count = 0
        for message in raw_dict:
            if len(only) != 0 and message not in only:
                continue
            if (skip_digits and message.isdigit()) or (message in skip):
                continue
            count += 1
            print(f"{message}:")
            pprint(raw_dict[message], indent=2)
            print("\n")
        if count > 0:
            print("-" * 100 + "\n")

        try:
            s = raw_dict["session_mesgs"][0]
            print(s["sport"], s["sub_sport"])
        except KeyError:
            ...
        print(raw_dict.keys(), "\n")
        for message in raw_dict:
            if len(only) != 0 and message not in only:
                continue
            if (skip_digits and message.isdigit()) or (message in skip):
                continue
            key = raw_dict[message]
            print(f"{message}: {len(key)} ({type(key)})")
        print("\n" + "#" * 80 + "\n")


def dump_wellness(args):
    into_file = None if args.file_output is None else Path(args.file_output)

    wellness = {}
    nfiles = len(args.filename)
    _LOG.info("Parsing %d files...", nfiles)
    for i, file in enumerate(args.filename, start=1):
        _LOG.debug("(%d/%d) Parsed fit file: '%s'", i, nfiles, file)
        merge_wellness_payloads(wellness, parse_garmin_fit_into_payload_wellness(file))
    wellness = WellnessPayload.model_validate(wellness)

    # derive missing if requested
    if args.derive_missing:
        for activity in wellness.activity:
            activity.derive_missing()

    json_handler(wellness.model_dump_json(indent=JSON_INDENT), into_file)
