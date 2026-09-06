import logging


def parse_activity_raw_dict(raw_dict):
    # file id section
    file_id_msg = raw_dict["file_id_mesgs"][0]
    dict = {"type": "activity"}
    assert file_id_msg["type"] == "activity"
    dict["creation_date"] = file_id_msg["time_created"]
    if len(file_id_msg) != 6:
        logging.warning("Not matching amount of fields in file_id section")

    # DELETE ONCE COMPLETED!!! #
    logging.warning("\x1b[1;33mWARN: activity parser is still a wip!\x1b[m\n")
    # DELETE ONCE COMPLETED!!! #

    return dict
