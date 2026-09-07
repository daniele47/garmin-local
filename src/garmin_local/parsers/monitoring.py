def parse_monitoring_raw_dict(raw_dict):
    # file id section
    file_id_msg = raw_dict["file_id_mesgs"][0]
    dict = {"type": "activity"}
    dict["creation_date"] = file_id_msg["time_created"]

    return dict
