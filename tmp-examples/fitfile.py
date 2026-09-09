#!/bin/env python

# pip install fitfile

import fitfile


def show(elem, name):
    print(f"\n{"-"*100}\n {name}")
    for i, e in enumerate(elem):
        print(f"({i}) ---> {e}")


f = fitfile.File("../watch/Monitor/M9600000.FIT")

show(f.monitoring_info, "monitoring_info")
show(f.monitoring, "monitoring")
show(f.unknown_279, "elevation")
# show(f.event, "event")

# file_id, device_info, software, unknown_355, unknown_484, monitoring_info, unknown_24, monitoring, ohr_settings, event, unknown_233, stress_level,
# respiration, <UnknownMessageType.unknown_279: 279>, pulse_ox, <UnknownMessageType.unknown_211: 211>
