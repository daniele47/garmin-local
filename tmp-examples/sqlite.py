import sqlite3
import sys
from pathlib import Path

from garmin_local.api.wellness import WellnessPayload

SCHEMA = """
CREATE TABLE IF NOT EXISTS monitoring (
    timestamp INTEGER PRIMARY KEY,
    heart_rate INTEGER,
    altitude REAL,
    respiration_rate REAL,
    oxygen_saturation INTEGER,
    stress_level INTEGER,
    body_battery INTEGER,
    floors_up INTEGER,
    floors_down INTEGER,
    steps INTEGER,
    calories INTEGER,
    moderate_activity_minutes INTEGER,
    vigorous_activity_minutes INTEGER,
    current_day_resting_heart_rate INTEGER,
    total_resting_heart_rate INTEGER
);
"""

FIELDS = [
    "heart_rate",
    "altitude",
    "respiration_rate",
    "oxygen_saturation",
    "stress_level",
    "body_battery",
    "floors_up",
    "floors_down",
    "steps",
    "calories",
    "moderate_activity_minutes",
    "vigorous_activity_minutes",
    "current_day_resting_heart_rate",
    "total_resting_heart_rate",
]


def init_db(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute(SCHEMA)
    conn.commit()
    return conn


def insert_wellness(conn: sqlite3.Connection, wellness: WellnessPayload):
    monitoring = wellness.monitoring

    timestamps = set()
    for field in FIELDS:
        timestamps.update(getattr(monitoring, field).keys())

    columns = ", ".join(["timestamp"] + FIELDS)
    placeholders = ", ".join(["?"] * (len(FIELDS) + 1))
    sql = f"INSERT OR REPLACE INTO monitoring ({columns}) VALUES ({placeholders})"

    rows = [(int(ts.timestamp()), *(getattr(monitoring, field).get(ts) for field in FIELDS)) for ts in timestamps]

    conn.executemany(sql, rows)
    conn.commit()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Please specify which wellness json file to use")
        sys.exit(1)
    loaded_json = Path(sys.argv[1]).read_text()
    wellness_api = WellnessPayload.model_validate_json(loaded_json)
    conn = init_db("/tmp/garmin.db")
    print("DB /tmp/garmin.db ready")
    insert_wellness(conn, wellness_api)
    print("Wellness json loaded into db")
