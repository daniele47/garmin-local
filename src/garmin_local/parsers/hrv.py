import garmin_local.utils as utils


def parse_hrv_raw_dict(raw_dict):
    import garmin_local.parsers as parsers
    dict = parsers.init_dict_id(raw_dict, "hrv")

    # hrv value section
    mesgs = raw_dict["hrv_value_mesgs"]
    fields = ["timestamp", "value"]
    dict["hrv_values"] = utils.pick_list(mesgs, fields)

    # event section
    mesgs = raw_dict["hrv_status_summary_mesgs"]
    fields = ["last_night_5_min_high", "last_night_average", "status"]
    dict["hrv_stats"] = utils.pick_list(mesgs, fields, allow_none_fields=True)

    return dict
