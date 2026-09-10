import logging
from .. import utils
from garmin_fit_sdk import convert_datetime_to_timestamp as date_to_gsecs
from garmin_fit_sdk import convert_timestamp_to_datetime as gsces_to_date


def parse_monitoring_raw_dict(raw_dict):
    from .. import parsers
    dict = parsers.init_dict_id(raw_dict, "monitoring")

    # spo2 section
    mesgs = raw_dict.get("spo2_data_mesgs")
    fields = ["timestamp", "reading_spo2"]
    dict["spo2"] = utils.pick(mesgs, fields, allow_none_dict=True)

    # respiration section
    def filter(x): return x["respiration_rate"] >= 0
    mesgs = raw_dict.get("respiration_rate_mesgs")
    fields = ["respiration_rate", "timestamp"]
    dict["respiration"] = utils.pick(mesgs, fields, filter_func=filter, allow_none_dict=True)

    # resting heart rate section
    mesgs = raw_dict["monitoring_hr_data_mesgs"]
    fields = ["current_day_resting_heart_rate", "resting_heart_rate", "timestamp"]
    dict["resting_heart_rate"] = utils.pick(mesgs, fields)

    # metabolic calories
    mesgs = raw_dict["monitoring_info_mesgs"]
    assert len(mesgs) == 1
    msg = mesgs[0]
    fields = ["resting_metabolic_rate"]
    dict["info"] = utils.pick(msg, fields)
    # __internally_useful_metadata__
    conversions_dict = {}  # only to compute missing data from cycles
    for i, activity in enumerate(msg["activity_type"]):
        ctc = msg["cycles_to_calories"][i]
        ctd = msg["cycles_to_distance"][i]
        conversions_dict[activity] = {"cycles_to_calories": ctc, "cycles_to_distance": ctd}

    # stress level section
    logging.debug("Manual handling of stress_level_mesgs list")
    mesgs = raw_dict.get("stress_level_mesgs")
    stress_list = []
    if mesgs is not None:
        for msg in mesgs:
            stress_level = msg["stress_level_value"]
            if stress_level < 0:
                stress_level = None
            assert msg[3] >= 0
            stress_dict = {
                "body_battery": msg[3],
                "stress_level": stress_level,
                "timestamp": msg["stress_level_time"],
            }
            stress_list.append(stress_dict)
    dict["stress_level"] = stress_list

    # activity/heart rate section
    logging.debug("Manual handling of monitoring_mesgs list")
    mesgs = raw_dict["monitoring_mesgs"]
    heart_rate_list = []
    climb_list = []
    intensity_min_list = []
    movement_list = []
    movement_buffer_dict = {}
    movement_initialized_set = set()
    movement_initialized = 0
    time = None
    for msg in mesgs:
        time_buffer = msg.get("timestamp")
        time_16 = msg.get("timestamp_16")
        assert time_buffer is None or time_16 is None
        if time_buffer is not None:  # full time
            time = time_buffer
        if time_16 is not None:  # 16 bit time
            time = gsces_to_date(utils.reconstruct_timestamp(date_to_gsecs(time), time_16))

        # heart rate
        heart_rate = msg.get("heart_rate")
        if heart_rate is not None:
            heart_rate_list.append({"heart_rate": heart_rate, "timestamp": time})

        # ascent / descent
        cum_ascent = msg.get(35)
        if cum_ascent is not None:
            cum_descent = msg.get(36)
            if cum_descent is not None:
                cum_descent /= 1000.
            cum_ascent /= 1000.
            climb_list.append({"cum_ascent": cum_ascent, "cum_descent": cum_descent, "timestamp": time})

        # intensity minutes
        low_intensity = msg.get(37)
        if low_intensity is not None:
            intensity_min_list.append({
                "low_intensity_minutes": msg[37],
                "high_intensity_minutes": msg[38],
                "timestamp": time,
            })

        # steps, distance, calories
        activity_type = msg.get("activity_type")
        if activity_type is not None:
            if movement_initialized == 0:
                if activity_type in movement_initialized_set:
                    movement_initialized = 1
                else:
                    movement_initialized_set.add(activity_type)
            if activity_type not in movement_buffer_dict:
                movement_buffer_dict[activity_type] = {}
            # get cum amounts x type
            match activity_type:
                case "walking" | "running":
                    cycles = msg["cycles"]
                    steps = cycles * 2
                    distance = conversions_dict[activity_type]["cycles_to_distance"] * cycles
                    calories = msg.get("active_calories")
                    if calories is not None:
                        movement_buffer_dict[activity_type]["cal"] = calories
                        movement_buffer_dict[activity_type]["steps"] = steps
                        movement_buffer_dict[activity_type]["dist"] = distance
                    else:
                        logging.debug(f"movement data lacks 'active_calories' field: {msg}")
                        continue
                case _:
                    calories = msg.get("active_calories")
                    if calories is not None:
                        movement_buffer_dict[activity_type]["cal"] = calories
                        movement_buffer_dict[activity_type]["steps"] = 0
                        movement_buffer_dict[activity_type]["dist"] = 0
                    else:
                        continue

            # remove partial init entries
            if movement_initialized == 1 and len(movement_list) >= 2:
                movement_list = movement_list[-1:]
                movement_initialized = 2

            # sum up all cumulative values and put into movement list
            total_steps = 0
            total_distance = 0
            total_calories = 0
            for i in movement_buffer_dict:
                val = movement_buffer_dict[i]
                total_calories += val.get("cal", 0)
                total_steps += val.get("steps", 0)
                total_distance += val.get("dist", 0)
            movement_list.append({
                "cum_calories": total_calories,
                "cum_steps": int(total_steps),
                "cum_distance": total_distance,
                "timestamp": time,
            })

            # clear useless entries that don't actually update anything
            if len(movement_list) >= 2:
                old1 = movement_list[-1]
                old2 = movement_list[-2]
                if old1["cum_calories"] == old2["cum_calories"] and \
                        old1["cum_steps"] == old2["cum_steps"] and \
                        old1["cum_distance"] == old2["cum_distance"]:
                    movement_list.pop()

    dict["heart_rate"] = heart_rate_list
    dict["climb"] = climb_list
    dict["intensity_minutes"] = intensity_min_list
    dict["movement"] = movement_list

    # elevation
    mesgs = raw_dict.get("279")
    elevation_list = []
    if mesgs is not None:
        for msg in mesgs:
            elevation_list.append({"elevation": msg[0] / 5 - 500, "timestamp": gsces_to_date(msg[253])})
    dict["elevation"] = elevation_list

    return dict
