import garmin_local.utils as utils
import logging


def parse_sleep_raw_dict(raw_dict):
    import garmin_local.parsers as parsers
    dict = parsers.init_dict_id(raw_dict, "sleep")

    # sleep assessment section
    mesgs = raw_dict["sleep_assessment_mesgs"]
    fields = ["average_stress_during_sleep", "awake_time_score", "awakenings_count", "awakenings_count_score", "combined_awake_score",
              "deep_sleep_score", "interruptions_score", "light_sleep_score", "overall_sleep_score", "rem_sleep_score", "sleep_duration_score",
              "sleep_quality_score", "sleep_recovery_score", "sleep_restlessness_score"]
    dict["sleep_stats"] = utils.pick(mesgs, fields)

    # sleep levels section
    mesgs = raw_dict["sleep_level_mesgs"]
    fields = ["timestamp", "sleep_level"]
    dict["sleep_levels"] = utils.pick(mesgs, fields)

    # event section
    logging.debug("Manual handling of event_mesgs list")
    events = []
    pair = [None, None]
    for event in raw_dict["event_mesgs"]:
        timestamp = event["timestamp"]
        match event["event_type"]:
            case "start":
                assert pair[0] is None and pair[1] is None
                pair[0] = timestamp
            case "stop":
                assert pair[0] is not None and pair[1] is None
                pair[1] = timestamp
                events.append(tuple(pair))
                pair = [None, None]
            case t:
                logging.warning(f"Unknown sleep event type: {t}")
    assert pair[0] is None and pair[1] is None
    dict["time_ranges"] = events

    return dict
