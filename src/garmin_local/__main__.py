from sys import argv

from .api.wellness_payload import WellnessPayload
from .parsers.garmin import parse_garmin_fit_file_into_payload

if __name__ == "__main__":
    parsed = {}
    for i in argv[1:]:
        parsed = parse_garmin_fit_file_into_payload(i, wellness_dict=parsed)

    wellness = WellnessPayload.model_validate(parsed)
    print(wellness.model_dump_json(indent=2))
