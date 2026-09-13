from json import dumps
from os import getenv
from sys import argv

from .api.wellness_payload import WellnessPayload
from .parsers.garmin import parse_garmin_fit_file_into_payload, parse_garmin_fit_file_into_raw

if __name__ == "__main__":
    parsed = {}
    ONLY_ENV = getenv("ONLY")
    SKIP_ENV = getenv("SKIP")
    NORAW = getenv("NORAW")
    NODICT = getenv("NODICT")
    NOAPI = getenv("NOAPI")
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

    for i in argv[1:]:
        print(i)

        if NORAW is not None:
            count = 0
            raw_dict = parse_garmin_fit_file_into_raw(i)
            for message in raw_dict:
                if len(only) != 0 and message not in only:
                    continue
                if (skip_digits and message.isdigit()) or (message in skip):
                    continue
                count += 1
                print(f"{message}:")
                print(dumps(raw_dict[message], indent=2))
                print("\n")
            if count > 0:
                print("-" * 100 + "\n")

            for message in raw_dict:
                if len(only) != 0 and message not in only:
                    continue
                if (skip_digits and message.isdigit()) or (message in skip):
                    continue
                key = raw_dict[message]
                print(f"{message}: {len(key)} ({type(key)})")
            print(parse_garmin_fit_file_into_raw(i).keys())
        if NODICT is not None:
            parsed = parse_garmin_fit_file_into_payload(i, wellness_dict=parsed)
        print("#" * 80)

    if NOAPI is not None:
        wellness = WellnessPayload.model_validate(parsed)
        print(wellness.model_dump_json(indent=2))
