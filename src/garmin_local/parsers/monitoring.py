def parse_monitoring_raw_dict(raw_dict):
    dict = {}

    # file id section
    file_id_msg = raw_dict["file_id_mesgs"][0]
    id_dict = {"type": "monitoring"}
    id_dict["creation_date"] = file_id_msg["time_created"]
    dict["id"] = id_dict

    return dict
