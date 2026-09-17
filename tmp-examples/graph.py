#!/bin/env python

import sys
from datetime import datetime, timedelta, timezone

from PySide6.QtCharts import (
    QChart,
    QChartView,
    QDateTimeAxis,
    QLineSeries,
    QValueAxis,
)
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsSimpleTextItem,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from garmin_local.api.wellness import WellnessPayload

BG_COLOR = QColor("#2b2b2b")
FG_COLOR = QColor("#e0e0e0")
MAX_LINE_COLOR = QColor("#ff3b30")


class ChartWindow(QMainWindow):
    def __init__(self, data: dict):
        super().__init__()

        self.data = data
        self.current_day = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        values = list(data.values())
        self.y_min = min(values)
        self.y_max = max(values)

        # --- Top bar ---
        self.btn_left = QPushButton("←")
        self.btn_right = QPushButton("→")
        self.label_day = QLabel()
        self.label_day.setAlignment(Qt.AlignCenter)
        self.label_day.setStyleSheet(f"color: {FG_COLOR.name()};")

        self.btn_left.clicked.connect(lambda: self.shift_day(-1))
        self.btn_right.clicked.connect(lambda: self.shift_day(1))

        top_bar = QHBoxLayout()
        top_bar.addWidget(self.btn_left)
        top_bar.addWidget(self.label_day, stretch=1)
        top_bar.addWidget(self.btn_right)

        # --- Chart ---
        self.series = QLineSeries()
        self.series.setPen(QPen(FG_COLOR, 2))

        self.max_series = QLineSeries()
        self.max_series.setPen(QPen(MAX_LINE_COLOR, 2))

        self.chart = QChart()
        self.chart.addSeries(self.series)
        self.chart.addSeries(self.max_series)

        self.chart.setBackgroundBrush(BG_COLOR)
        self.chart.setPlotAreaBackgroundBrush(BG_COLOR)
        self.chart.setPlotAreaBackgroundVisible(True)
        self.chart.legend().hide()

        self.axis_x = QDateTimeAxis()
        self.axis_x.setFormat("HH:mm")
        self.axis_x.setTickCount(6)
        self.axis_x.setLabelsColor(FG_COLOR)
        self.axis_x.setGridLineColor(QColor("#444444"))
        self.axis_x.setLinePenColor(FG_COLOR)
        self.chart.addAxis(self.axis_x, Qt.AlignBottom)
        self.series.attachAxis(self.axis_x)
        self.max_series.attachAxis(self.axis_x)

        self.axis_y = QValueAxis()
        self.axis_y.setRange(self.y_min, self.y_max)
        self.axis_y.setLabelsColor(FG_COLOR)
        self.axis_y.setGridLineColor(QColor("#444444"))
        self.axis_y.setLinePenColor(FG_COLOR)
        self.chart.addAxis(self.axis_y, Qt.AlignLeft)
        self.series.attachAxis(self.axis_y)
        self.max_series.attachAxis(self.axis_y)

        self.chart_view = QChartView(self.chart)
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        self.chart_view.setBackgroundBrush(BG_COLOR)

        self.max_label = QGraphicsSimpleTextItem()
        self.max_label.setBrush(MAX_LINE_COLOR)
        self.chart.scene().addItem(self.max_label)

        # --- Layout ---
        layout = QVBoxLayout()
        layout.addLayout(top_bar)
        layout.addWidget(self.chart_view, stretch=1)

        container = QWidget()
        container.setLayout(layout)
        container.setStyleSheet(f"background-color: {BG_COLOR.name()};")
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
        self.max_series.clear()
        self.max_label.setText("")

        if not day_data:
            self.axis_x.setRange(day_start, day_end)
            return

        for ts, v in day_data:
            self.series.append(int(ts.timestamp() * 1000), v)

        day_max = max(v for _, v in day_data)
        t0 = int(day_start.timestamp() * 1000)
        t1 = int(day_end.timestamp() * 1000)
        self.max_series.append(t0, day_max)
        self.max_series.append(t1, day_max)

        self.max_label.setText(f"max: {day_max}")
        pos = self.chart.mapToPosition(QPointF(t1, day_max), self.max_series)
        self.max_label.setPos(pos)

        self.axis_x.setRange(day_start, day_end)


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
    
    try:
        wellness = WellnessPayload.model_validate_json(Path(sys.argv[1]).read_text())
    except:
        wellness = parse_garmin_fit_into_payload_wellness([Path(i) for i in sys.argv[1:]], validate=True)
    data = wellness.monitoring.calories
    data = cumulativize_by_day(data)

    app = QApplication(sys.argv)
    window = ChartWindow(data)
    window.resize(800, 600)
    window.show()
    sys.exit(app.exec())
