import datetime

# COORDINATES CONVERSION #


def semicircle_to_degrees(semicircle: int):
    assert isinstance(semicircle, int), "Semicircle must be int"
    return semicircle * (180 / 2**31)


def degrees_to_semicircle(degrees):
    assert isinstance(degrees, float), "Degrees must be float"
    return int(round(degrees / (180 / 2**31)))


# DATETIME CONVERSION #


GARMIN_EPOCH = datetime.datetime(1989, 12, 31, 0, 0, 0, tzinfo=datetime.UTC)
UNIX_EPOCH = datetime.datetime(1970, 1, 1, 0, 0, 0, tzinfo=datetime.UTC)
GARMIN_TO_UNIX_OFFSET = int((GARMIN_EPOCH - UNIX_EPOCH).total_seconds())


def garmin_to_unix(garmin_seconds):
    assert isinstance(garmin_seconds, int), "Garmin seconds must be int"
    return garmin_seconds + GARMIN_TO_UNIX_OFFSET


def unix_to_garmin(unix_seconds):
    assert isinstance(unix_seconds, int), "Unix seconds must be int"
    return unix_seconds - GARMIN_TO_UNIX_OFFSET


def garmin_to_datetime(garmin_seconds):
    assert isinstance(garmin_seconds, int), "Garmin seconds must be int"
    return GARMIN_EPOCH + datetime.timedelta(seconds=garmin_seconds)


def unix_to_datetime(unix_seconds):
    assert isinstance(unix_seconds, int), "Unix seconds must be int"
    return datetime.datetime.fromtimestamp(unix_seconds, tz=datetime.UTC)


def datetime_to_garmin(dt):
    assert isinstance(dt, datetime.datetime), "dt must be a datetime object"
    return int((dt - GARMIN_EPOCH).total_seconds())


def datetime_to_unix(dt):
    assert isinstance(dt, datetime.datetime), "dt must be a datetime object"
    return int((dt - UNIX_EPOCH).total_seconds())
