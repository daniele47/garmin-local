def parse_activity_raw_dict(raw_dict):
    dict = {"type": "activity"}
    dict["creation_date"] = raw_dict["file_id_mesgs"][0]["time_created"]

    # DELETE ONCE COMPLETED!!! #
    import sys
    sys.stderr.write("\x1b[1;33mWARN: activity parser is still a wip!\x1b[m\n")
    # DELETE ONCE COMPLETED!!! #

    return dict
