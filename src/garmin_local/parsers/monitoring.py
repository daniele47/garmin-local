import garmin_local.utils as utils


def parse_monitoring_raw_dict(raw_dict):
    import garmin_local.parsers as parsers
    dict = parsers.init_dict_id(raw_dict, "monitoring")

    # spo2 section
    mesgs = raw_dict["spo2_data_mesgs"]
    fields = ["timestamp", "reading_spo2"]
    dict["spo2"] = utils.pick_list(mesgs, fields)

    # respiration section
    mesgs = raw_dict["respiration_rate_mesgs"]
    fields = ["respiration_rate", "timestamp"]
    dict["respiration"] = utils.pick_list(mesgs, fields)

    # stress level section
    mesgs = raw_dict["stress_level_mesgs"]
    fields = ["stress_level_time", "stress_level_value"]
    dict["stress_level"] = utils.pick_list(mesgs, fields)

    # resting heart rate section
    mesgs = raw_dict["monitoring_hr_data_mesgs"]
    fields = ["current_day_resting_heart_rate",
              "resting_heart_rate", "timestamp"]
    dict["resting_hr"] = utils.pick_list(mesgs, fields)

    return dict
