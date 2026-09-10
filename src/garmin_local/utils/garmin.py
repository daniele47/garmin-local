# TIME METHODS #
def reconstruct_timestamp(last_full_ts, timestamp_16):
    assert isinstance(last_full_ts, int) and isinstance(timestamp_16, int)
    nxt = (last_full_ts & 0xFFFF_0000) + (timestamp_16 & 0xFFFF)
    if last_full_ts > nxt:
        nxt += 0x1_0000
    return nxt


# ELEVATION CONVERSION #
def elevation_meters_to_val(meters):
    assert isinstance(meters, (int, float))
    return (meters + 500) * 5


def elevation_val_to_meters(val):
    assert isinstance(val, int)
    return (val / 5) - 500
