from pprint import pprint
from .api.wellness_payload import WellnessPayload
from datetime import datetime


def main():
    raw = {
        "hrv": {
            datetime(2026, 9, 9, 10, 0, ): 70,
            datetime(2026, 9, 9, 10, 5, ): 72,
            datetime(2026, 9, 9, 10, 10, ): 69,
        },
        "sleep": [
            {
                "stats": None,
                "time_range": {
                    "start": datetime(2026, 9, 6, 3, 12, 57, ),
                    "end": datetime(2026, 9, 6, 8, 33, 57, ),
                },
                "levels": [
                    {
                        "time_range": {
                            "start": datetime(2026, 9, 6, 3, 12, 57, ),
                            "end": datetime(2026, 9, 6, 8, 33, 57, ),
                        },
                        "level": "light",
                    }
                ],
            }
        ],
    }
    wellness = WellnessPayload.model_validate(raw)
    raw_new = wellness.model_dump()
    print()
    pprint(wellness)
    raw_new["sleep"] = None
    print()
    pprint(wellness)


if __name__ == "__main__":
    main()
