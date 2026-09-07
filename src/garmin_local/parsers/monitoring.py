def parse_monitoring_raw_dict(raw_dict):
    import garmin_local.parsers as parsers
    dict = parsers.init_dict_id(raw_dict, "monitoring")

    return dict
