#!/bin/env python

#!/bin/env python

import sys
import random
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtWebEngineWidgets import QWebEngineView
import folium
from branca.colormap import LinearColormap

# Generate random coords
coords = [
    [46.4983, 7.5678],   # Start - Kandersteg
    [46.5012, 7.5723],
    [46.5056, 7.5789],
    [46.5101, 7.5856],
    [46.5145, 7.5923],
    [46.5189, 7.5989],
    [46.5234, 7.6056],
    [46.5278, 7.6123],
    [46.5322, 7.6189],
    [46.5367, 7.6256]    # End - Oeschinen Lake
]

# Generate random "speed" values for each point (0-10)
speeds = [random.uniform(0, 10) for _ in range(len(coords))]

# Create map
m = folium.Map(location=[0, 0], zoom_start=2)

# Create a colormap: blue (slow) -> yellow -> red (fast)
colormap = LinearColormap(['blue', 'yellow', 'red'], vmin=0, vmax=10)
colormap.caption = 'Speed (arbitrary units)'
colormap.add_to(m)

# Draw the path as colored segments
for i in range(len(coords) - 1):
    # Get color for this segment (average of start/end speeds)
    avg_speed = (speeds[i] + speeds[i+1]) / 2
    color = colormap(avg_speed)

    folium.PolyLine(
        [coords[i], coords[i+1]],
        color=color,
        weight=5,
        opacity=1.0
    ).add_to(m)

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
