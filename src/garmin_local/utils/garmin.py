from pydantic import validate_call


# TIME METHODS #
@validate_call(validate_return=True)
def reconstruct_timestamp(last_full_ts: int, timestamp_16: int) -> int:
    nxt = (last_full_ts & 0xFFFF_0000) + (timestamp_16 & 0xFFFF)
    if last_full_ts > nxt:
        nxt += 0x1_0000
    return nxt


# ELEVATION CONVERSION #
@validate_call(validate_return=True)
def elevation_meters_to_val(meters: float) -> int:
    return int(round((meters + 500) * 5))


@validate_call(validate_return=True)
def elevation_val_to_meters(val: int) -> float:
    return (val / 5) - 500
