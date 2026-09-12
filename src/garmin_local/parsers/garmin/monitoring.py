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
        insert_with_crash_on_conflict(elevation_dict, timestamp, elevation)
    monitoring_dict["elevation"] = elevation_dict

    # respiration
    respiration_dict = monitoring_dict.setdefault("respiration_rate", {})
    mesgs = raw_dict.get("respiration_rate_mesgs") or []
    for msg in mesgs:
        respiration = msg["respiration_rate"]
        timestamp = msg["timestamp"]
        if respiration > 0:
            insert_with_crash_on_conflict(respiration_dict, timestamp, respiration)
    monitoring_dict["respiration_rate"] = respiration_dict

    # oxygen saturation
    spo2_dict = monitoring_dict.setdefault("oxygen_saturation", {})
    mesgs = raw_dict.get("spo2_data_mesgs") or []
    for msg in mesgs:
        spo2 = msg["reading_spo2"]
        timestamp = msg["timestamp"]
        insert_with_crash_on_conflict(spo2_dict, timestamp, spo2)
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
            insert_with_crash_on_conflict(stress_dict, timestamp, stress)
        insert_with_crash_on_conflict(bodybattery_dict, timestamp, bodybattery)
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
        insert_with_crash_on_conflict(curr_day_resting_hr_dict, timestamp, day_hr)
        insert_with_crash_on_conflict(total_resting_hr_dict, timestamp, tot_hr)
    monitoring_dict["current_day_resting_heart_rate"] = curr_day_resting_hr_dict
    monitoring_dict["total_resting_heart_rate"] = total_resting_hr_dict

    # __internal__ : cycles -> distance factors
    mesgs = raw_dict["monitoring_info_mesgs"]
    assert len(mesgs) == 1
    msg = mesgs[0]
    cycles_to_distance = {}
    types = msg["activity_type"]
    assert len(types) == 2
    for i, activity in enumerate(types):
        assert activity in ["walking", "running"]
        cycles_to_distance[activity] = msg["cycles_to_distance"][i]

    # movement stats
    heart_rate_dict = monitoring_dict.setdefault("heart_rate", {})
    low_intensity_min_dict = monitoring_dict.setdefault("low_intensity_min", {})
    high_intensity_min_dict = monitoring_dict.setdefault("high_intensity_min", {})
    floors_up_dict = monitoring_dict.setdefault("floors_up", {})
    steps_dict = monitoring_dict.setdefault("steps", {})
    distance_dict = monitoring_dict.setdefault("distance", {})
    calories_dict = monitoring_dict.setdefault("calories", {})
    mesgs = raw_dict.get("monitoring_mesgs") or []
    time = None
    low_prev = None
    high_prev = None
    floors_up_prev = None
    cum_steps = {}
    cum_distance = {}
    cum_calories = {}
    prev_steps = 0
    prev_distance = 0
    prev_calories = 0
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
        if heart_rate is not None and heart_rate > 0:
            insert_with_crash_on_conflict(heart_rate_dict, time, heart_rate)

        # intensity minutes
        low_int = msg.get(37)
        high_int = msg.get(38)
        if low_int is not None:
            delta = low_int - (low_prev or 0)
            if low_prev is not None and delta != 0:
                insert_with_crash_on_conflict(low_intensity_min_dict, time, delta)
            low_prev = low_int
        if high_int is not None:
            delta = high_int - (high_prev or 0)
            if high_prev is not None and delta != 0:
                insert_with_crash_on_conflict(high_intensity_min_dict, time, delta)
            high_prev = high_int

        # floors up
        floor_up = msg.get(35)
        if floor_up is not None:
            floor_up = floor_up // 3000
            delta = floor_up - (floors_up_prev or 0)
            if floors_up_prev is not None and delta != 0:
                insert_with_crash_on_conflict(floors_up_dict, time, delta)
            floors_up_prev = floor_up

        # calories, step, distance
        activity_type = msg.get("activity_type")
        if activity_type is not None:
            cycles = msg.get("cycles")
            calories = msg.get("active_calories")
            if activity_type in cycles_to_distance:
                cum_steps[activity_type] = cycles * 2
                cum_distance[activity_type] = cycles * cycles_to_distance[activity_type]
            if calories:
                cum_calories[activity_type] = calories

            tot_steps = sum(cum_steps.values())
            tot_distance = sum(cum_distance.values())
            tot_calories = sum(cum_calories.values())
            delta_steps = tot_steps - prev_steps
            delta_distance = tot_distance - prev_distance
            delta_calories = tot_calories - prev_calories
            prev_steps = tot_steps
            prev_distance = tot_distance
            prev_calories = tot_calories
            if "duration_min" not in msg:
                if delta_steps:
                    insert_with_crash_on_conflict(steps_dict, time, delta_steps)
                if delta_distance:
                    insert_with_crash_on_conflict(distance_dict, time, delta_distance)
                if delta_calories:
                    insert_with_crash_on_conflict(calories_dict, time, delta_calories)

    monitoring_dict["heart_rate"] = heart_rate_dict
    monitoring_dict["low_intensity_min"] = low_intensity_min_dict
    monitoring_dict["high_intensity_min"] = high_intensity_min_dict
    monitoring_dict["floors_up"] = floors_up_dict
    monitoring_dict["steps"] = steps_dict
    monitoring_dict["distance"] = distance_dict
    monitoring_dict["calories"] = calories_dict

    return wellness_dict
