#!/bin/env python

import sys
from datetime import datetime, timedelta, timezone

from PySide6.QtCharts import QChart, QChartView, QDateTimeAxis, QLineSeries, QValueAxis
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class ChartWindow(QMainWindow):
    def __init__(self, data: dict):
        super().__init__()

        self.data = data  # dict[datetime, value]
        self.current_day = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        # Global Y range
        values = list(data.values())
        self.y_min = min(values)
        self.y_max = max(values)

        # --- Top bar ---
        self.btn_left = QPushButton("←")
        self.btn_right = QPushButton("→")
        self.label_day = QLabel()
        self.label_day.setAlignment(Qt.AlignCenter)

        self.btn_left.clicked.connect(lambda: self.shift_day(-1))
        self.btn_right.clicked.connect(lambda: self.shift_day(1))

        top_bar = QHBoxLayout()
        top_bar.addWidget(self.btn_left)
        top_bar.addWidget(self.label_day, stretch=1)
        top_bar.addWidget(self.btn_right)

        # --- Chart ---
        self.series = QLineSeries()
        self.chart = QChart()
        self.chart.addSeries(self.series)

        self.axis_x = QDateTimeAxis()
        self.axis_x.setFormat("HH:mm")
        self.axis_x.setTickCount(6)
        self.chart.addAxis(self.axis_x, Qt.AlignBottom)
        self.series.attachAxis(self.axis_x)

        self.axis_y = QValueAxis()
        self.axis_y.setRange(self.y_min, self.y_max)
        self.chart.addAxis(self.axis_y, Qt.AlignLeft)
        self.series.attachAxis(self.axis_y)

        self.chart_view = QChartView(self.chart)
        self.chart_view.setRenderHint(QPainter.Antialiasing)

        # --- Layout ---
        layout = QVBoxLayout()
        layout.addLayout(top_bar)
        layout.addWidget(self.chart_view, stretch=1)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.update_day()

    def shift_day(self, days: int):
        self.current_day += timedelta(days=days)
        self.update_day()

    def update_day(self):
        day_start = self.current_day
        day_end = day_start + timedelta(days=1)
        self.label_day.setText(day_start.strftime("%d-%m-%Y"))

        day_data = sorted((ts, v) for ts, v in self.data.items() if day_start <= ts < day_end)

        self.series.clear()
        for ts, v in day_data:
            self.series.append(int(ts.timestamp() * 1000), v)

        self.axis_x.setRange(day_start, day_end)
        # Y axis stays fixed — no setRange call here


def cumulativize_by_day(data: dict) -> dict:
    from collections import defaultdict

    days = defaultdict(list)
    for ts, v in data.items():
        days[ts.date()].append((ts, v))

    result = {}
    for day, points in days.items():
        points.sort()
        total = 0
        for ts, v in points:
            total += v
            result[ts] = total
    return result


if __name__ == "__main__":
    from pathlib import Path

    from garmin_local.parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness

    # Example data
    now = datetime.now(timezone.utc)
    wellness = parse_garmin_fit_into_payload_wellness([Path(i) for i in sys.argv[1:]], validate=True)
    data = wellness.monitoring.calories
    data = cumulativize_by_day(data)

    app = QApplication(sys.argv)
    window = ChartWindow(data)
    window.resize(800, 600)
    window.show()
    sys.exit(app.exec())
