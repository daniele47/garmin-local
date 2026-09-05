#!/bin/env python

import sys
import datetime
from dateutil import parser
from dateutil.parser import ParserError

# Constants
GARMIN_EPOCH = datetime.datetime(1989, 12, 31, 0, 0, 0, tzinfo=datetime.UTC)
UNIX_EPOCH = datetime.datetime(1970, 1, 1, 0, 0, 0, tzinfo=datetime.UTC)
GARMIN_TO_UNIX_OFFSET = int(
    (GARMIN_EPOCH - UNIX_EPOCH).total_seconds())  # 631065600


def garmin_to_unix(garmin_seconds):
    """Convert Garmin seconds (since 1989-12-31) to Unix seconds (since 1970-01-01)."""
    return garmin_seconds + GARMIN_TO_UNIX_OFFSET


def unix_to_garmin(unix_seconds):
    """Convert Unix seconds (since 1970-01-01) to Garmin seconds (since 1989-12-31)."""
    return unix_seconds - GARMIN_TO_UNIX_OFFSET


def garmin_to_datetime(garmin_seconds):
    """Convert Garmin seconds to a datetime object."""
    return GARMIN_EPOCH + datetime.timedelta(seconds=garmin_seconds)


def unix_to_datetime(unix_seconds):
    """Convert Unix seconds to a datetime object."""
    return datetime.datetime.fromtimestamp(unix_seconds, tz=datetime.UTC)


def datetime_to_garmin(dt):
    """Convert a datetime object to Garmin seconds."""
    return int((dt - GARMIN_EPOCH).total_seconds())


def datetime_to_unix(dt):
    """Convert a datetime object to Unix seconds."""
    return int((dt - UNIX_EPOCH).total_seconds())


def parse_date_string(date_str):
    """Parse various date formats into a datetime object."""
    # Try common formats first
    formats = [
        "%Y-%m-%d",           # 2024-07-04
        "%Y/%m/%d",           # 2024/07/04
        "%d %B %Y",           # 4 July 2024
        "%d %b %Y",           # 4 Jul 2024
        "%B %d, %Y",          # July 4, 2024
        "%b %d, %Y",          # Jul 4, 2024
        "%d-%m-%Y",           # 04-07-2024
        "%m-%d-%Y",           # 07-04-2024
        "%d.%m.%Y",           # 04.07.2024
        "%Y%m%d",             # 20240704
    ]

    for fmt in formats:
        try:
            return datetime.datetime.strptime(date_str, fmt).replace(tzinfo=datetime.UTC)
        except ValueError:
            continue

    # Try dateutil parser for more flexible parsing
    try:
        return parser.parse(date_str).replace(tzinfo=datetime.UTC)
    except (ParserError, TypeError):
        raise ValueError(f"Could not parse date: '{date_str}'")


def print_results(garmin_seconds, unix_seconds, dt):
    """Print all three representations."""
    print(f"Garmin seconds:  {garmin_seconds}")
    print(f"Unix seconds:    {unix_seconds}")
    print(f"Human readable:  {dt.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"ISO format:      {dt.isoformat()}")


def print_help():
    """Print usage information."""
    print("Usage: ./time_convert.py <value>")
    print()
    print("Input can be:")
    print("  - Garmin timestamp (integer, seconds since 1989-12-31)")
    print("  - Unix timestamp (integer, seconds since 1970-01-01)")
    print("  - Date string (e.g., '2024-07-04', '4 July 2024', 'July 4, 2024')")
    print()
    print("Examples:")
    print("  ./time_convert.py 985072705")
    print("  ./time_convert.py 1617234567")
    print("  ./time_convert.py '2024-07-04'")
    print("  ./time_convert.py '4 July 2024'")
    print("  ./time_convert.py 'July 4, 2024'")
    print("  ./time_convert.py '2024-07-04 14:30:00'")


if len(sys.argv) != 2:
    print_help()
    sys.exit(1)

input_value = sys.argv[1].strip()

# Try to parse as a number first
try:
    value = float(input_value)

    # Check if it's an integer (Garmin or Unix timestamp)
    if value.is_integer():
        garmin_seconds = int(value)

        # Check if it's a Garmin timestamp (likely > 0 and < ~2^31)
        # Garmin timestamps are usually 600M-2B seconds
        # Unix timestamps are usually 1B-2B seconds
        # We need to detect which one it is
        if garmin_seconds < 600_000_000:
            # This is probably a Unix timestamp (before 1989-12-31)
            # Convert to Garmin seconds
            unix_seconds = garmin_seconds
            garmin_seconds = unix_to_garmin(unix_seconds)
            dt = unix_to_datetime(unix_seconds)
            print("Detected as: Unix timestamp")
            print_results(garmin_seconds, unix_seconds, dt)
        else:
            # This is probably a Garmin timestamp
            unix_seconds = garmin_to_unix(garmin_seconds)
            dt = garmin_to_datetime(garmin_seconds)
            print("Detected as: Garmin timestamp")
            print_results(garmin_seconds, unix_seconds, dt)
    else:
        print(f"Error: '{input_value}' is not an integer timestamp")
        print("Timestamps must be whole numbers.")
        sys.exit(1)

except ValueError:
    # Not a number, try parsing as a date string
    try:
        dt = parse_date_string(input_value)
        garmin_seconds = datetime_to_garmin(dt)
        unix_seconds = datetime_to_unix(dt)
        print(f"Detected as: Date string ('{input_value}')")
        print_results(garmin_seconds, unix_seconds, dt)
    except ValueError as e:
        print(f"Error: {e}")
        print()
        print_help()
        sys.exit(1)
