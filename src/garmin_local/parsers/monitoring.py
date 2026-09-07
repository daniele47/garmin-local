import garmin_local.utils as utils
from garmin_fit_sdk import convert_datetime_to_timestamp as date_to_gsecs
from garmin_fit_sdk import convert_timestamp_to_datetime as gsces_to_date


def parse_monitoring_raw_dict(raw_dict):
    import garmin_local.parsers as parsers
    dict = parsers.init_dict_id(raw_dict, "monitoring")

    # spo2 section
    mesgs = raw_dict.get("spo2_data_mesgs")
    fields = ["timestamp", "reading_spo2"]
    dict["spo2"] = utils.pick_list(mesgs, fields, allow_none_dict=True)

    # respiration section
    def filter(x): x["respiration_rate"] >= 0
    mesgs = raw_dict.get("respiration_rate_mesgs")
    fields = ["respiration_rate", "timestamp"]
    dict["respiration"] = utils.pick_list(mesgs, fields, filter_func=filter, allow_none_dict=True)

    # stress level section
    def filter(x): x["stress_level_value"] >= 0
    mesgs = raw_dict.get("stress_level_mesgs")
    fields = ["stress_level_time", "stress_level_value"]
    dict["stress_level"] = utils.pick_list(mesgs, fields, filter_func=filter, allow_none_dict=True)

    # resting heart rate section
    mesgs = raw_dict["monitoring_hr_data_mesgs"]
    fields = ["current_day_resting_heart_rate",
              "resting_heart_rate", "timestamp"]
    dict["resting_hr"] = utils.pick_list(mesgs, fields)

    # activity/heart rate section
    mesgs = raw_dict["monitoring_mesgs"]
    heart_rate_list = []
    time = None
    for msg in mesgs:
        time_buffer = msg.get("timestamp")
        time_16 = msg.get("timestamp_16")
        assert time_buffer is None or time_16 is None
        if time_buffer is not None:  # full time
            time = time_buffer
        if time_16 is not None:  # 16 bit time
            gsecs = date_to_gsecs(time)
            time = utils.reconstruct_timestamp(gsecs, time_16)
            time = gsces_to_date(time)

        # heart rate
        heart_rate = msg.get("heart_rate")
        if heart_rate is not None:
            heart_rate_list.append({"heart_rate": heart_rate,
                                    "timestamp": time})
        # TODO: steps, intensity minutes, calories:
        #   - needs to understand how to deduce them from dictionaries with
        #       `activity_type` inside `monitoring_mesgs`

    dict["heart_rate"] = heart_rate_list

    # TODO: floors, autodetected movement:
    #   - floors via `279` key, which contains array of dict like
    #       {0: 3530, 253: 1157562240} this, where:
    #       - 0   = altitude (3530 / 5 - 500 to get proper altitude (206m)
    #       - 253 = garmin seconds timestamp
    #   - sedentary vs moving from event_mesgs (parse event activity type)

    return dict
