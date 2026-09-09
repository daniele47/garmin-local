import garmin_local.utils as utils
from garmin_fit_sdk import convert_datetime_to_timestamp as date_to_gsecs
from garmin_fit_sdk import convert_timestamp_to_datetime as gsces_to_date


def parse_monitoring_raw_dict(raw_dict):
    import garmin_local.parsers as parsers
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

    # stress level section
    def filter(x): return x["stress_level_value"] >= 0
    mesgs = raw_dict.get("stress_level_mesgs")
    fields = ["stress_level_time", "stress_level_value", 3]
    rename_mapping = {3: "body_battery", "stress_level_time": "timestamp", "stress_level_value": "stress_level"}
    dict["stress_level"] = utils.pick(mesgs, fields, filter_func=filter, allow_none_dict=True, rename_mapping=rename_mapping)

    # resting heart rate section
    mesgs = raw_dict["monitoring_hr_data_mesgs"]
    fields = ["current_day_resting_heart_rate", "resting_heart_rate", "timestamp"]
    dict["resting_heart_rate"] = utils.pick(mesgs, fields)

    # infos
    info_dict = {}
    conversions_dict = {}  # only to compute missing data from cycles
    mesgs = raw_dict["monitoring_info_mesgs"]
    assert len(mesgs) == 1
    msg = mesgs[0]
    info_dict["resting_metabolic_rate"] = msg["resting_metabolic_rate"]
    for i, activity in enumerate(msg["activity_type"]):
        ctc = msg["cycles_to_calories"][i]
        ctd = msg["cycles_to_distance"][i]
        conversions_dict[activity] = {"cycles_to_calories": ctc, "cycles_to_distance": ctd}
    dict["info"] = info_dict

    # activity/heart rate section
    mesgs = raw_dict["monitoring_mesgs"]
    heart_rate_list = []
    climb_list = []
    intensity_min_list = []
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
            climb_list.append({"cum_ascent": msg[35], "cum_descent": msg.get(36), "timestamp": time})

        # intensity minutes
        low_intensity = msg.get(37)
        if low_intensity is not None:
            intensity_min_list.append({
                "low_intensity_minutes": msg[37],
                "high_intensity_minutes": msg[38],
                "timestamp": time,
            })

        # steps, distance, calories
        # ### TODO: get not cumulative (keep run/walk split ?)                ###
        # ### get distance via the cycles * <factor> (it's a field somewhere) ###

    dict["heart_rate"] = heart_rate_list
    dict["climb"] = climb_list
    dict["intensity_minutes"] = intensity_min_list

    # elevation
    mesgs = raw_dict.get("279")
    elevation_list = []
    if mesgs is not None:
        for msg in mesgs:
            elevation_list.append({"elevation": msg[0] / 5 - 500, "timestamp": gsces_to_date(msg[253])})
    dict["elevation"] = elevation_list

    return dict
