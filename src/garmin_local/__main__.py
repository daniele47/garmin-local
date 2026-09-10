from pydantic import BaseModel
from pprint import pprint
from .api.wellness_payload import WellnessPayload
from datetime import datetime


def type_tree(model):
    out = {}
    for name, field in model.model_fields.items():
        a = field.annotation
        out[name] = _expand(a)
    return out


def _expand(a):
    origin = getattr(a, "__origin__", None)
    args = getattr(a, "__args__", ())
    if isinstance(a, type) and issubclass(a, BaseModel):
        return type_tree(a)
    if origin is list:
        return [_expand(args[0])]
    if origin is not None and len(args) == 2:
        return {f"<{_expand(args[0])}>": _expand(args[1])}
    if str(a).startswith("typing.Optional") or "None" in str(a):
        return " | ".join(_expand(x) if not isinstance(x, type) else x.__name__ for x in args)
    return getattr(a, "__name__", str(a))


def main():
    raw = {
        "hrv": [{
            "values": {
                datetime(2026, 9, 9, 10, 0, ): 70,
                datetime(2026, 9, 9, 10, 5, ): 72,
                datetime(2026, 9, 9, 10, 10, ): 69, }
        }],
        "sleep": [
            {
                "levels": [
                    {
                        "time_range": {
                            "start": datetime(2026, 9, 6, 3, 12, 57, ),
                            "end": datetime(2026, 9, 6, 8, 33, 57, ),
                        },
                        "value": "light",
                    }
                ],
            }
        ],
    }
    wellness = WellnessPayload.model_validate(raw)
    raw_new = wellness.model_dump()
    print("-"*100)
    pprint(wellness)
    print("-"*100)
    pprint(raw_new)
    print("-"*100)

    # print(json.dumps(WellnessPayload.model_json_schema(), indent=2))
    # print("-"*100)


if __name__ == "__main__":
    main()
