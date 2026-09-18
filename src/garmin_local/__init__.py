import sys
from pathlib import Path

from garmin_local.api.wellness import WellnessPayload, merge_wellness_payloads
from garmin_local.errors import EmptyPayloadError
from garmin_local.parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness


def main():
    wellness = {}
    files = len(sys.argv) - 1
    for i, f in enumerate(sys.argv[1:]):
        msg = f"({i}/{files}) Parsing file {f}: "
        try:
            f = Path(f)
            merge_wellness_payloads(wellness, parse_garmin_fit_into_payload_wellness(f))
            sys.stderr.write(f"\033[K{msg} OK!\r")
        except EmptyPayloadError as e:
            sys.stderr.write(f"\033[K{msg}: {e}!\n")
    print(WellnessPayload.model_validate(wellness).model_dump_json(indent=2))


if __name__ == "__main__":
    main()
