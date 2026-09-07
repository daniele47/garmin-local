# NOTE: multi sport activities NOT supported! if needed, write a new parser
#       that splits a multi session activity into N single pseudo activities!

import garmin_local.utils as utils


def parse_activity_raw_dict(raw_dict):
    session_mesgs = raw_dict["session_mesgs"]
    assert len(session_mesgs) == 1
    match session_mesgs[0]["sport"], session_mesgs[0]["sub_sport"]:
        case "running", "generic":
            return parse_activity_raw_dict_running(raw_dict)
        case sport, subsport:
            raise ValueError(f"unsupported sport type: '{sport}, {subsport}'")


def parse_activity_raw_dict_running(raw_dict):
    dict = {}

    # file id section
    file_id_msg = raw_dict["file_id_mesgs"][0]
    id_dict = {"type": "activity"}
    id_dict["creation_date"] = file_id_msg["time_created"]

    # session section
    session_msg = raw_dict["session_mesgs"][0]
    id_dict["sport"] = session_msg["sport"]
    id_dict["sub-sport"] = session_msg["sport"]
    dict["id"] = id_dict
    fields = \
        [
            # AVERAGES #
            "avg_heart_rate",
            "avg_power",
            "avg_stance_time",
            "avg_step_length",
            "avg_temperature",
            "avg_vertical_oscillation",
            "avg_vertical_ratio",
            "enhanced_avg_speed",
            # MAXIMUM #
            "enhanced_max_speed",
            "max_heart_rate",
            "max_power",
            "max_temperature",
            # MINIMUM #
            "min_temperature",
            # TOTALS #
            "total_anaerobic_training_effect",
            "total_ascent",
            "total_calories",
            "total_descent",
            "total_distance",
            "total_elapsed_time",
            "total_strides",
            "total_timer_time",
            "total_training_effect",
            "total_work",
            # OTHERS #
            "metabolic_calories",
            "normalized_power",
        ]
    session_dict = utils.pick(session_msg, fields)
    session_dict["avg_cadence"] = session_msg["avg_cadence"] + \
        session_msg["avg_fractional_cadence"]
    session_dict["max_cadence"] = session_msg["max_cadence"] + \
        session_msg["max_fractional_cadence"]
    dict["session"] = session_dict

    return dict
