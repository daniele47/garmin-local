#!/bin/env python

# pip install PyQt6 PyQt6-WebEngine folium

import sys
import math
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
m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=12,
    control_scale=True
)

# Create colormap - no CSS bullshit, just use the built-in styling
colormap = LinearColormap(
    ['#313695', '#4575b4', '#74add1', '#abd9e9',
     '#fee090', '#fdae61', '#f46d43', '#d73027'],
    vmin=1,
    vmax=10,
    caption='Speed'
)

# Make it step-based for cleaner legend
colormap = colormap.to_step(index=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
colormap.add_to(m)

# Draw the path
folium.PolyLine(
    coords,
    color='black',
    weight=10,
    opacity=1.0
).add_to(m)

for i in range(len(coords) - 1):
    avg_speed = (speeds[i] + speeds[i+1]) / 2
    color = colormap(avg_speed)

    folium.PolyLine(
        [coords[i], coords[i+1]],
        color=color,
        weight=5,
        opacity=1.0
    ).add_to(m)

# Fit the map
m.fit_bounds(
    [[min_lat - lat_margin, min_lon - lon_margin],
     [max_lat + lat_margin, max_lon + lon_margin]],
    padding=(20, 20)
)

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

m.get_root().html.add_child(folium.Element(legend_css), name='legend_style')

# Native window
app = QApplication(sys.argv)
window = QMainWindow()
window.setWindowTitle('Interactive Map - Speed Gradient')
window.setGeometry(100, 100, 1200, 800)

web_view = QWebEngineView()
web_view.setHtml(m.get_root().render())
window.setCentralWidget(web_view)

window.show()
sys.exit(app.exec())
