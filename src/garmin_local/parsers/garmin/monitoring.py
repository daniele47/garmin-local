from garmin_fit_sdk import convert_datetime_to_timestamp as date_to_gsecs
from garmin_fit_sdk import convert_timestamp_to_datetime
from garmin_fit_sdk import convert_timestamp_to_datetime as gsces_to_date

from garmin_local.utils.garmin import elevation_val_to_meters, reconstruct_timestamp

from ...utils.ops import insert_with_crash_on_conflict


def parse_garmin_fit_raw_into_payload_monitoring(raw_dict: dict, wellness_dict: dict | None = None) -> dict:
    type_name = "monitoring"
    if wellness_dict is None:
        wellness_dict = {}
    if type_name not in wellness_dict:
        wellness_dict[type_name] = {}
    monitoring_dict = wellness_dict[type_name]

    # elevation
    elevation_dict = monitoring_dict.setdefault("elevation", {})
    mesgs = raw_dict.get("279") or []
    for msg in mesgs:
        elevation = elevation_val_to_meters(msg[0])
        timestamp = convert_timestamp_to_datetime(msg[253])
        elevation_dict = insert_with_crash_on_conflict(elevation_dict, timestamp, elevation)
    monitoring_dict["elevation"] = elevation_dict

    # respiration
    respiration_dict = monitoring_dict.setdefault("respiration_rate", {})
    mesgs = raw_dict.get("respiration_rate_mesgs") or []
    for msg in mesgs:
        respiration = msg["respiration_rate"]
        timestamp = msg["timestamp"]
        if respiration > 0:
            respiration_dict = insert_with_crash_on_conflict(respiration_dict, timestamp, respiration)
    monitoring_dict["respiration_rate"] = respiration_dict

    # oxygen saturation
    spo2_dict = monitoring_dict.setdefault("oxygen_saturation", {})
    mesgs = raw_dict.get("spo2_data_mesgs") or []
    for msg in mesgs:
        spo2 = msg["reading_spo2"]
        timestamp = msg["timestamp"]
        spo2_dict = insert_with_crash_on_conflict(spo2_dict, timestamp, spo2)
    monitoring_dict["oxygen_saturation"] = spo2_dict

    # stress level and body battery
    stress_dict = monitoring_dict.setdefault("stress_level", {})
    bodybattery_dict = monitoring_dict.setdefault("body_battery", {})
    mesgs = raw_dict.get("stress_level_mesgs") or []
    for msg in mesgs:
        stress = msg["stress_level_value"]
        bodybattery = msg[3]
        timestamp = msg["stress_level_time"]
        if stress >= 0:
            stress_dict = insert_with_crash_on_conflict(stress_dict, timestamp, stress)
        bodybattery_dict = insert_with_crash_on_conflict(bodybattery_dict, timestamp, bodybattery)
    monitoring_dict["stress_level"] = stress_dict
    monitoring_dict["body_battery"] = bodybattery_dict

    # resting heart rate
    curr_day_resting_hr_dict = monitoring_dict.setdefault("current_day_resting_heart_rate", {})
    total_resting_hr_dict = monitoring_dict.setdefault("total_resting_heart_rate", {})
    mesgs = raw_dict.get("monitoring_hr_data_mesgs") or []
    for msg in mesgs:
        day_hr = msg["current_day_resting_heart_rate"]
        tot_hr = msg["resting_heart_rate"]
        timestamp = msg["timestamp"]
        curr_day_resting_hr_dict = insert_with_crash_on_conflict(curr_day_resting_hr_dict, timestamp, day_hr)
        total_resting_hr_dict = insert_with_crash_on_conflict(total_resting_hr_dict, timestamp, tot_hr)
    monitoring_dict["current_day_resting_heart_rate"] = curr_day_resting_hr_dict
    monitoring_dict["total_resting_heart_rate"] = total_resting_hr_dict

    # movement stats
    heart_rate_dict = monitoring_dict.setdefault("heart_rate", {})
    mesgs = raw_dict.get("monitoring_mesgs") or []
    time = None
    for msg in mesgs:
        time_buffer = msg.get("timestamp")
        time_16 = msg.get("timestamp_16")
        assert time_buffer is None or time_16 is None
        if time_buffer is not None:  # full time
            time = time_buffer
        if time_16 is not None:  # 16 bit time
            time = gsces_to_date(reconstruct_timestamp(date_to_gsecs(time), time_16))

        # heart rate
        heart_rate = msg.get("heart_rate")
        if heart_rate is not None:
            heart_rate_dict = insert_with_crash_on_conflict(heart_rate_dict, time, heart_rate)

    monitoring_dict["heart_rate"] = heart_rate_dict

    return wellness_dict
