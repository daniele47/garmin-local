#!/bin/env python

import sys
import random
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtWebEngineWidgets import QWebEngineView
import folium
from branca.colormap import LinearColormap

# Generate random coords
coords = [
    [48.86193, 2.288804],
    [48.861781, 2.288584],
    [48.861748, 2.288635],
    [48.861613, 2.288438],
    [48.861571, 2.288376],
    [48.861529, 2.288316],
    [48.861495, 2.288266],
    [48.86142, 2.288156],
    [48.86137, 2.288083],
    [48.861278, 2.287998],
    [48.861156, 2.287923],
    [48.860997, 2.287881],
    [48.860916, 2.287834],
    [48.860832, 2.287731],
    [48.860747, 2.287608],
    [48.860659, 2.287741],
    [48.860366, 2.287308],
    [48.860262, 2.287476],
    [48.859776, 2.288261],
    [48.859737, 2.28805],
    [48.85969, 2.2879],
    [48.859618, 2.287738],
    [48.859518, 2.28755],
    [48.859018, 2.286805],
    [48.858984, 2.286727],
    [48.858935, 2.286542],
    [48.858616, 2.284957],
    [48.858602, 2.284851],
    [48.858646, 2.284826],
    [48.858678, 2.284773],
    [48.858692, 2.284709],
    [48.85869, 2.284645],
    [48.858671, 2.284598],
    [48.858648, 2.284563],
    [48.858593, 2.284535],
    [48.858599, 2.284407],
    [48.859217, 2.283063],
    [48.859691, 2.282095],
    [48.860022, 2.281468],
    [48.860237, 2.281067],
    [48.860273, 2.281002],
    [48.859986, 2.279863],
    [48.859769, 2.278919],
    [48.859725, 2.278985],
    [48.859701, 2.27911],
    [48.859639, 2.279192],
    [48.859378, 2.279495],
    [48.859089, 2.279862],
    [48.859119, 2.279918],
    [48.859075, 2.279957],
    [48.859045, 2.279966],
    [48.858666, 2.280438],
    [48.858656, 2.280507],
]

# Generate random "speed" values for each point (0-10)
speeds = [random.uniform(0, 10) for _ in range(len(coords))]

# Calculate bounds of the path
lats = [c[0] for c in coords]
lons = [c[1] for c in coords]
min_lat, max_lat = min(lats), max(lats)
min_lon, max_lon = min(lons), max(lons)

# Add some margin (10% padding)
lat_margin = (max_lat - min_lat) * 0.1
lon_margin = (max_lon - min_lon) * 0.1
center_lat = (min_lat + max_lat) / 2
center_lon = (min_lon + max_lon) / 2

# Create map centered on the path
m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=12,
    control_scale=True
)

# Create a colormap: blue (slow) -> yellow -> red (fast)
colormap = LinearColormap(['blue', 'yellow', 'red'], vmin=0, vmax=10)
colormap.caption = 'Speed (arbitrary units)'
colormap.add_to(m)

# First: draw a single continuous black outline of the entire path
folium.PolyLine(
    coords,
    color='black',
    weight=7,
    opacity=1.0
).add_to(m)

# Second: draw the colored segments on top
for i in range(len(coords) - 1):
    avg_speed = (speeds[i] + speeds[i+1]) / 2
    color = colormap(avg_speed)

    folium.PolyLine(
        [coords[i], coords[i+1]],
        color=color,
        weight=5,
        opacity=1.0
    ).add_to(m)

# Fit the map to the path bounds with padding
m.fit_bounds(
    [[min_lat - lat_margin, min_lon - lon_margin],
     [max_lat + lat_margin, max_lon + lon_margin]],
    padding=(20, 20)
)

# Native window
app = QApplication(sys.argv)
window = QMainWindow()
window.setWindowTitle('Interactive Map')
window.setGeometry(100, 100, 1200, 800)

web_view = QWebEngineView()
web_view.setHtml(m.get_root().render())
window.setCentralWidget(web_view)

window.show()
sys.exit(app.exec())
