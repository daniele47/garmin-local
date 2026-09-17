#!/bin/env python

import sys
from pathlib import Path

from garmin_local.conversions.gpx_activity import convert_activity_into_gpx
from garmin_local.parsers.garmin.activity import parse_garmin_fit_into_payload_activity
from garmin_local.serializers.gpx import serialize_payload_gpx_into_gpx

src = Path(sys.argv[1])
dst = Path(sys.argv[2])

assert src.exists()

activity_api = parse_garmin_fit_into_payload_activity(src, validate=True)
gpx_api = convert_activity_into_gpx(activity_api)
serialize_payload_gpx_into_gpx(gpx_api, dst)
