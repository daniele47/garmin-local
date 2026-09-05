#!/bin/env python

import sys


def semicircle_to_degrees(semicircle):
    """Convert semicircles to decimal degrees."""
    return semicircle * (180 / 2**31)


def degrees_to_semicircle(degrees):
    """Convert decimal degrees to semicircles."""
    return int(round(degrees / (180 / 2**31)))


def is_number(value):
    """Check if value is a number (int or float, excluding bool)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


if len(sys.argv) != 2:
    print("Usage: ./coords_convert.py <coordinate>")
    print("Example: ./coords_convert.py 373473280")
    print("Example: ./coords_convert.py 37.473280")
    sys.exit(1)

try:
    coord = float(sys.argv[1])
except ValueError:
    print(f"Error: '{sys.argv[1]}' is not a valid number")
    sys.exit(1)

# Check if it's an integer (semicircles) or float (degrees)
if coord.is_integer():
    # It's an integer → treat as semicircles, convert to degrees
    degrees = semicircle_to_degrees(int(coord))
    print(f"Semicircles: {int(coord)} → Decimal degrees: {degrees:.6f}")
else:
    # It's a float → treat as degrees, convert to semicircles
    semicircles = degrees_to_semicircle(coord)
    print(f"Decimal degrees: {coord:.6f} → Semicircles: {semicircles}")
