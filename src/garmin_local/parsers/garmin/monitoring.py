from garmin_fit_sdk import convert_datetime_to_timestamp as date_to_gsecs
from garmin_fit_sdk import convert_timestamp_to_datetime as gsces_to_date
from pydantic import validate_call

from ...api.fit.monitoring import MonitoringPayload, merge_monitoring_payloads
from ...utils.garmin import altitude_val_to_meters, reconstruct_timestamp
from ...utils.ops import insert_with_crash_on_conflict
from . import FitInput, parse_garmin_fit_into_raw_dict


@validate_call(validate_return=True)
def parse_garmin_fit_into_payload_monitoring(fit_input: FitInput | list[FitInput], validate: bool = False) -> dict | MonitoringPayload:
    if isinstance(fit_input, list):
        parsed = {}
        for i in fit_input:
            merge_monitoring_payloads(parsed, parse_garmin_fit_into_payload_monitoring(i))
        if validate:
            return MonitoringPayload.model_validate(parsed)
        return parsed

    fit_input = parse_garmin_fit_into_raw_dict(fit_input)
    monitoring_dict = merge_monitoring_payloads({}, {})

    # altitude
    altitude_dict = monitoring_dict["altitude"]
    mesgs = fit_input.get("279") or []
    for msg in mesgs:
        altitude = altitude_val_to_meters(msg[0])
        timestamp = gsces_to_date(msg[253])
        insert_with_crash_on_conflict(altitude_dict, timestamp, altitude)

    # respiration
    respiration_dict = monitoring_dict["respiration_rate"]
    mesgs = fit_input.get("respiration_rate_mesgs") or []
    for msg in mesgs:
        respiration = msg["respiration_rate"]
        timestamp = msg["timestamp"]
        if respiration > 0:
            insert_with_crash_on_conflict(respiration_dict, timestamp, respiration)

    # oxygen saturation
    spo2_dict = monitoring_dict["oxygen_saturation"]
    mesgs = fit_input.get("spo2_data_mesgs") or []
    for msg in mesgs:
        spo2 = msg.get("reading_spo2")
        timestamp = msg["timestamp"]
        if spo2 is not None:
            insert_with_crash_on_conflict(spo2_dict, timestamp, spo2)

    # stress level and body battery
    stress_dict = monitoring_dict["stress_level"]
    bodybattery_dict = monitoring_dict.setdefault("body_battery", {})
    mesgs = fit_input.get("stress_level_mesgs") or []
    for msg in mesgs:
        stress = msg["stress_level_value"]
        bodybattery = msg.get(3)
        timestamp = msg["stress_level_time"]
        if stress >= 0:
            insert_with_crash_on_conflict(stress_dict, timestamp, stress)
        if bodybattery is not None:
            insert_with_crash_on_conflict(bodybattery_dict, timestamp, bodybattery)

    # resting heart rate
    curr_day_resting_hr_dict = monitoring_dict["current_day_resting_heart_rate"]
    total_resting_hr_dict = monitoring_dict["total_resting_heart_rate"]
    mesgs = fit_input.get("monitoring_hr_data_mesgs") or []
    for msg in mesgs:
        day_hr = msg["current_day_resting_heart_rate"]
        tot_hr = msg["resting_heart_rate"]
        timestamp = msg["timestamp"]
        insert_with_crash_on_conflict(curr_day_resting_hr_dict, timestamp, day_hr)
        insert_with_crash_on_conflict(total_resting_hr_dict, timestamp, tot_hr)

    # movement stats
    heart_rate_dict = monitoring_dict["heart_rate"]
    moderate_activity_min_dict = monitoring_dict["moderate_activity_minutes"]
    vigorous_activity_min_dict = monitoring_dict["vigorous_activity_minutes"]
    floors_up_dict = monitoring_dict["floors_up"]
    floors_down_dict = monitoring_dict["floors_down"]
    steps_dict = monitoring_dict["steps"]
    calories_dict = monitoring_dict["calories"]
    mesgs = fit_input.get("monitoring_mesgs") or []
    time = None
    floors_up_prev = None
    floors_down_prev = None
    cum_steps = {}
    cum_calories = {}
    prev_steps = 0
    prev_calories = 0
    in_daily_cum_msg = True
    for msg in mesgs:
        if in_daily_cum_msg and "duration_min" not in msg:
            in_daily_cum_msg = False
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
        moderate_min = msg.get("moderate_activity_minutes")
        if moderate_min:
            insert_with_crash_on_conflict(moderate_activity_min_dict, time, moderate_min)
        vigorous_min = msg.get("vigorous_activity_minutes")
        if vigorous_min:
            insert_with_crash_on_conflict(vigorous_activity_min_dict, time, vigorous_min)

        # floors up
        floor_up = msg.get(35)
        if floor_up is not None:
            floor_up = floor_up // 3000
            if floor_up > 0:
                if floors_up_prev is not None:
                    delta = floor_up - floors_up_prev
                    # Ignore counter resets instead of recording negative floors.
                    if delta > 0:
                        insert_with_crash_on_conflict(floors_up_dict, time, delta)
                floors_up_prev = floor_up

        # floors down
        floor_down = msg.get(36)
        if floor_down is not None:
            floor_down = floor_down // 3000
            if floor_down > 0:
                if floors_down_prev is not None:
                    delta = floor_down - floors_down_prev
                    # Ignore counter resets instead of recording negative floors.
                    if delta > 0:
                        insert_with_crash_on_conflict(floors_down_dict, time, delta)
                floors_down_prev = floor_down

        # calories, step
        activity_type = msg.get("activity_type")
        if activity_type is not None:
            calories = msg.get("active_calories")
            cycles = msg.get("cycles")
            if calories:
                cum_calories[activity_type] = calories
            if cycles:
                assert activity_type in ["walking", "running"]
                cum_steps[activity_type] = cycles * 2

            tot_steps = sum(cum_steps.values())
            tot_calories = sum(cum_calories.values())
            delta_steps = tot_steps - prev_steps
            delta_calories = tot_calories - prev_calories
            prev_steps = tot_steps
            prev_calories = tot_calories
            if "duration_min" in msg:
                if not in_daily_cum_msg:
                    if delta_steps:
                        steps_dict[time] = steps_dict.get(time, 0) + delta_steps
                    if delta_calories:
                        calories_dict[time] = calories_dict.get(time, 0) + delta_calories
            else:
                if delta_steps:
                    insert_with_crash_on_conflict(steps_dict, time, delta_steps)
                if delta_calories:
                    insert_with_crash_on_conflict(calories_dict, time, delta_calories)

    if validate:
        return MonitoringPayload.model_validate(monitoring_dict)
    return monitoring_dict
