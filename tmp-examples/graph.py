import sys
from pathlib import Path

import numpy as np
import pyqtgraph as pg
from PyQt6 import QtWidgets
from sortedcontainers import SortedDict

from garmin_local.api.fit.wellness import WellnessPayload

# Example data
file = Path(sys.argv[1])
wellness = WellnessPayload.model_validate_json(file.read_text())
data = wellness.monitoring.heart_rate
CUMULATIVIZE = False
data = SortedDict((t.astimezone(), v) for t, v in data.items())

# Convert to numpy arrays
times = np.array([t.timestamp() for t in data])
values = np.array(list(data.values()))

if CUMULATIVIZE:
    days = np.array([t.date() for t in data])
    starts = np.r_[True, days[1:] != days[:-1]]
    daily_starts = np.flatnonzero(starts)
    values = np.cumsum(values)
    values -= np.repeat(
        np.r_[0, values[daily_starts[1:] - 1]],
        np.diff(np.r_[daily_starts, len(values)]),
    )

# Render graph
app = QtWidgets.QApplication([])
plot = pg.PlotWidget(axisItems={"bottom": pg.DateAxisItem(orientation="bottom")})
plot.setWindowTitle("My Time Series")
plot.setLabel("left", "Value")
plot.setLabel("bottom", "Time")
plot.plot(times, values, pen="cyan")
plot.showGrid(x=True, y=True, alpha=0.3)
plot.resize(1200, 700)
plot.show()
app.exec()
