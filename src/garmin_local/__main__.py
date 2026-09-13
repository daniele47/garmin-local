from os import getenv
from pprint import pprint
from sys import argv

from .api.wellness_payload import WellnessPayload
from .parsers.garmin import parse_garmin_fit_into_raw_dict
from .parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness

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
        if NOAPI is None:
            parsed = parse_garmin_fit_into_payload_wellness(i, wellness_dict=parsed)

        if NODICT is None or NORAW is None:
            print(i)

        if NORAW is None:
            count = 0
            raw_dict = parse_garmin_fit_into_raw_dict(i)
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
                raw_dict = parse_garmin_fit_into_raw_dict(i)
                s = raw_dict["session_mesgs"][0]
                print(s["sport"], s["sub_sport"])
            except KeyError:
                ...
            print(parse_garmin_fit_into_raw_dict(i).keys(), "\n")
            for message in raw_dict:
                if len(only) != 0 and message not in only:
                    continue
                if (skip_digits and message.isdigit()) or (message in skip):
                    continue
                key = raw_dict[message]
                print(f"{message}: {len(key)} ({type(key)})")
        if NODICT is None:
            print("-" * 100 + "\n")
            parsed_single = parse_garmin_fit_into_payload_wellness(i, wellness_dict=parsed)
            pprint(parsed_single)
        if NODICT is None or NORAW is None:
            print("\n" + "#" * 80 + "\n")

    if NOAPI is None:
        wellness = WellnessPayload.model_validate(parsed)
        print(wellness.model_dump_json(indent=2))
