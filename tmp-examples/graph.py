#!/bin/env python

from sys import argv

import matplotlib.pyplot as plt

from garmin_local.api.wellness_payload import WellnessPayload
from garmin_local.parsers.garmin import parse_garmin_fit_file_into_payload


def quick_plot(data: dict):
    """Plot a {timestamp: value} dict with minimal effort."""
    if not data:
        print("No data to plot")
        return

    timestamps = sorted(data.keys())
    values = [data[t] for t in timestamps]

    plt.figure(figsize=(12, 4))
    plt.plot(timestamps, values, marker=".", linestyle="-")
    plt.grid(True, alpha=0.3)

    # Auto-fit: add 5% margin
    y_min, y_max = min(values), max(values)
    margin = (y_max - y_min) * 0.05 or 1
    plt.ylim(y_min - margin, y_max + margin)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    parsed = {}
    for i in argv[1:]:
        parsed = parse_garmin_fit_file_into_payload(i, wellness_dict=parsed)

    wellness_payload = WellnessPayload.model_validate(parsed)

    quick_plot(wellness_payload.monitoring.current_day_resting_heart_rate)
