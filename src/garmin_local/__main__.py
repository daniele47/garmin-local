from sys import argv
from pprint import pprint
from .parsers.garmin import parse_garmin_fit_file_into_payload
from .api.wellness_payload import WellnessPayload

if __name__ == "__main__":
    parsed = parse_garmin_fit_file_into_payload(argv[1])
    parsed = parse_garmin_fit_file_into_payload(argv[1], wellness_dict=parsed)
    # pprint(parsed)

    wellness = WellnessPayload.model_validate(parsed)
    print(wellness.model_dump_json(indent=2))
