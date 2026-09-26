#!/bin/env python

# pip install PyQt6 PyQt6-WebEngine folium

from pathlib import Path
import sys
import math
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtWebEngineWidgets import QWebEngineView
import folium
from branca.colormap import LinearColormap
from garmin_local.parsers.gpx import parse_gpx_into_gpx_payload
from garmin_local.parsers.garmin.activity import parse_garmin_fit_into_payload_activity

# Generate random coords
coords = []
try:
    gpx = parse_gpx_into_gpx_payload(Path(sys.argv[1]), validate=True)
    for i in gpx.points:
        coords.append([i.latitude, i.longitude])
except Exception: # noqa
    activity = parse_garmin_fit_into_payload_activity(Path(sys.argv[1]), validate=True)
    for i in activity.points:
        val = activity.points[i]
        if val.latitude is not None and val.longitude is not None:
            coords.append([val.latitude, val.longitude])


# Generate realistic speed values
speeds = []
for i in range(len(coords)):
    progress = i / len(coords)

    if progress < 0.2:
        speed = 2 + (progress / 0.2) * 3
    elif progress < 0.5:
        speed = 5 + ((progress - 0.2) / 0.3) * 3
    elif progress < 0.7:
        speed = 8 + math.sin(progress * 20) * 0.5
    elif progress < 0.9:
        speed = 8 - ((progress - 0.7) / 0.2) * 3
    else:
        speed = 5 - ((progress - 0.9) / 0.1) * 3

    speed += (i % 3) * 0.1 - 0.15
    speeds.append(max(1, min(10, speed)))

# Calculate bounds
lats = [c[0] for c in coords]
lons = [c[1] for c in coords]
min_lat, max_lat = min(lats), max(lats)
min_lon, max_lon = min(lons), max(lons)

lat_margin = (max_lat - min_lat) * 0.1
lon_margin = (max_lon - min_lon) * 0.1
center_lat = (min_lat + max_lat) / 2
center_lon = (min_lon + max_lon) / 2

# Create map
m = folium.Map(location=[center_lat, center_lon], zoom_start=12, control_scale=True)

# Create colormap - no CSS bullshit, just use the built-in styling
colormap = LinearColormap(["#313695", "#4575b4", "#74add1", "#abd9e9", "#fee090", "#fdae61", "#f46d43", "#d73027"], vmin=1, vmax=10, caption="Speed")

# Make it step-based for cleaner legend
colormap = colormap.to_step(index=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
colormap.add_to(m)

# Draw the path
folium.PolyLine(coords, color="black", weight=10, opacity=1.0).add_to(m)

for i in range(len(coords) - 1):
    avg_speed = (speeds[i] + speeds[i + 1]) / 2
    color = colormap(avg_speed)

    folium.PolyLine([coords[i], coords[i + 1]], color=color, weight=5, opacity=1.0).add_to(m)

# Fit the map
m.fit_bounds([[min_lat - lat_margin, min_lon - lon_margin], [max_lat + lat_margin, max_lon + lon_margin]], padding=(20, 20))

legend_css = """
<style>
.legend {
    background: white !important;
    border: 3px solid black !important;
}
.legend text {
    fill: black !important;
    stroke: black !important;
    stroke-width: 0.5px !important;
}
</style>
"""

m.get_root().html.add_child(folium.Element(legend_css), name="legend_style")

# Native window
app = QApplication(sys.argv)
window = QMainWindow()
window.setWindowTitle("Interactive Map - Speed Gradient")
window.setGeometry(100, 100, 1200, 800)

web_view = QWebEngineView()
web_view.setHtml(m.get_root().render())
window.setCentralWidget(web_view)

window.show()
sys.exit(app.exec())
