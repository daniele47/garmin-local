import sys
from pathlib import Path

import numpy as np
import pyqtgraph as pg
from PyQt6 import QtWidgets

from garmin_local.api.wellness import WellnessPayload

# Example data
file = Path(sys.argv[1])
wellness = WellnessPayload.model_validate_json(file.read_text())
data = wellness.monitoring.heart_rate

# Convert to arrays
times = np.array([t.timestamp() for t in data])

values = np.array(list(data.values()))


app = QtWidgets.QApplication([])

plot = pg.PlotWidget()
plot.setWindowTitle("My Time Series")
plot.setLabel("left", "Value")
plot.setLabel("bottom", "Time")

plot.plot(times, values, pen="cyan")

# Interactive:
# - left-drag  = pan
# - wheel      = zoom
# - right-drag = zoom
# - double click / auto range = reset depending on config
plot.showGrid(x=True, y=True, alpha=0.3)

plot.resize(1200, 700)
plot.show()

app.exec()
