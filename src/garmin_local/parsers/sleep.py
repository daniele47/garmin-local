import garmin_local.utils as utils
import logging


def parse_sleep_raw_dict(raw_dict):
    import garmin_local.parsers as parsers
    dict = parsers.init_dict_id(raw_dict, "sleep")

    # sleep assessment section
    mesgs = raw_dict["sleep_assessment_mesgs"]
    fields = [
        "average_stress_during_sleep",
        "awake_time_score",
        "awakenings_count",
        "awakenings_count_score",
        "combined_awake_score",
        "deep_sleep_score",
        "interruptions_score",
        "light_sleep_score",
        "overall_sleep_score",
        "rem_sleep_score",
        "sleep_duration_score",
        "sleep_quality_score",
        "sleep_recovery_score",
        "sleep_restlessness_score",
    ]
    dict["sleep_stats"] = utils.pick_list(mesgs, fields)

    # sleep levels section
    mesgs = raw_dict["sleep_level_mesgs"]
    fields = ["timestamp", "sleep_level"]
    dict["sleep_levels"] = utils.pick_list(mesgs, fields)

    # event section
    mesgs = raw_dict["event_mesgs"]
    fields = ["timestamp", "event_type"]
    dict["events"] = utils.pick_list(mesgs, fields)
    if len(mesgs) != 2:
        logging.warning(f"{len(mesgs)} instead of 2 expected sleep events!")

    return dict
