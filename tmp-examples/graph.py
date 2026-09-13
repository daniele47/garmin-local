#!/bin/env python

from sys import argv

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from garmin_local.api.wellness_payload import WellnessPayload
from garmin_local.parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness


def quick_plot(data: dict):
    """Plot a {timestamp: value} dict with minimal effort."""
    if not data:
        print("No data to plot")
        return

    timestamps_utc = sorted(data.keys())
    timestamps_local = [t.astimezone().replace(tzinfo=None) for t in timestamps_utc]
    values = [data[t] for t in timestamps_utc]

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(timestamps_local, values, marker=".", linestyle="-")
    ax.grid(True, alpha=0.3)

    # Format x-axis as YYYY-MM-DD hh:mm
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d %H:%M"))
    fig.autofmt_xdate()

    # Auto-fit: add 5% margin
    y_min, y_max = min(values), max(values)
    margin = (y_max - y_min) * 0.05 or 1
    ax.set_ylim(y_min - margin, y_max + margin)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    parsed = {}
    for i in argv[1:]:
        parsed = parse_garmin_fit_into_payload_wellness(i, wellness_dict=parsed)

    wellness_payload = WellnessPayload.model_validate(parsed)

    quick_plot(wellness_payload.monitoring.elevation)
