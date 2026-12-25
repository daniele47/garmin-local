import logging
import shutil
import subprocess
import sys
from datetime import timedelta
from filecmp import cmp
from json import dumps, loads
from pathlib import Path

from ..api.fit.activity import ActivityPayload
from ..api.fit.monitoring import merge_monitoring_payloads
from ..api.fit.wellness import WellnessPayload, merge_wellness_payloads
from ..cli.prompt import Prompt
from ..parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness
from .utils import *

_LOG = logging.getLogger(__name__)


def backup_update(args):
    _backup_update(Path(args.src), Path(args.dst), args.delete_src, args.mkdir, args.operator, args.rewrite)
    if args.parse or Prompt._PROMPT.question(f"Do you want to parse '{args.dst}' files"):
        _backup_parse(Path(args.dst), args.clear, args.clear_aggregated, args.skip_files, args.skip_aggregated)


def backup_parse(args):
    _backup_parse(Path(args.dir), args.clear, args.clear_aggregated, args.skip_files, args.skip_aggregated)


def _find_files(base_dir: Path, dirs=DIRS) -> list[Path]:
    files = []
    for directory in dirs:
        path = Path(base_dir) / directory
        if not path.is_dir():
            continue
        files.extend(file.relative_to(base_dir) for file in path.iterdir() if file.is_file())
    return files


def _backup_parse(src_dir: Path, clear_parsed: bool, clear_parsed_monthly: bool, skip_files: bool, skip_aggregated: bool):
    original_dir = src_dir / ORIGINAL_DIR
    parsed_dir = src_dir / PARSED_DIR
    parsed_monthly_dir = src_dir / PARSED_AGGREGATED
    parsed_month_metadata_file = parsed_monthly_dir / PARSED_MONTH_METADATA_FILE

    # find files to parse
    files = [i for i in _find_files(original_dir)]
    if len(files) == 0:
        _LOG.error("No file was found! Quitting...")
        sys.exit(1)

    # cleanup parsed if requested and create dir structure
    if clear_parsed and parsed_dir.exists():
        _LOG.info("Cleaning up parsed directory: %s", parsed_dir)
        shutil.rmtree(parsed_dir)
    if (clear_parsed or clear_parsed_monthly) and parsed_monthly_dir.exists():
        _LOG.info("Cleaning up parsed directory: %s", parsed_monthly_dir)
        shutil.rmtree(parsed_monthly_dir)
    for directory in [*[parsed_dir / d for d in DIRS], parsed_monthly_dir]:
        if not directory.exists():
            _LOG.info("Creating missing parser directory: %s", directory)
            directory.mkdir(parents=True, exist_ok=True)

    # parse file by file, if parsed file is missing
    files_to_parse = ((original_dir / f, parsed_dir / Path(str(f) + ".json.gz")) for f in _find_files(original_dir))
    files_to_parse = [(i, f) for (i, f) in files_to_parse if not f.exists()]
    CACHED_COORDS = []
    nfiles_to_parse = len(files_to_parse)
    if len(files_to_parse) == 0:
        _LOG.info("All files are already parsed!")
    else:
        _LOG.info("Parsing %d files...", nfiles_to_parse)
        for i, (source_file, parsed_file) in enumerate(files_to_parse, start=1):
            if not parsed_file.is_file():
                parsed = parse_garmin_fit_into_payload_wellness(source_file, validate=True)
            else:
                parsed = WellnessPayload.model_validate_json(read_maybe_compressed_text(parsed_file))
            _LOG.debug("(%d/%d) Parsed file: %s", i, nfiles_to_parse, source_file)
            for activity in parsed.activity:
                activity.derive_missing(derive_extras=False)
                CACHED_COORDS.extend(activity.get_sessions_first_coords())
            if not parsed_file.is_file():
                data = parsed.model_dump_json(indent=JSON_INDENT) + "\n"
                write_compressed(parsed_file, data)
    CACHED_ADMINS = query_reverse_geocoder(CACHED_COORDS)
    # second pass after single geocode query
    _LOG.info("Filling all files with just computed extras...")
    for _, parsed_file in files_to_parse:
        parsed = WellnessPayload.model_validate_json(read_maybe_compressed_text(parsed_file))
        for activity in parsed.activity:
            activity.derive_extras([CACHED_COORDS, CACHED_ADMINS])
        data = parsed.model_dump_json(indent=JSON_INDENT) + "\n"
        write_compressed(parsed_file, data)

    # (1) parse files to cumulate into monthly wellness
    CHUNK_SIZE = 1000
    already_parsed = []
    collected_monthly = []
    if parsed_month_metadata_file.is_file():
        try:
            already_parsed = loads(read_maybe_compressed_text(parsed_month_metadata_file))["collected_files"]
            _LOG.info("Loading already parsed file names from '%s'...", parsed_month_metadata_file)
        except Exception as e:
            _LOG.warn("Ignored invalid metadata file (%s) for error: '%s'", parsed_month_metadata_file, e)
    files_to_parse = sorted(set(_find_files(parsed_dir)) - {Path(f) for f in already_parsed})
    nfiles_to_parse = len(files_to_parse)
    if skip_files:
        _LOG.info("Not parsing files, as specified via flag!")
    elif nfiles_to_parse > 0:
        for i in range(0, nfiles_to_parse, CHUNK_SIZE):
            to_parse = files_to_parse[i : i + CHUNK_SIZE]
            _parse_monthly_wellness(to_parse, parsed_dir, parsed_monthly_dir)
    else:
        _LOG.info("All files are already collected!")
    collected_monthly = sorted({str(s) for s in already_parsed} | {str(s) for s in files_to_parse})

    # write metadata json file
    json_metadata = {"collected_files": collected_monthly}
    write_compressed(parsed_month_metadata_file, dumps(json_metadata, indent=JSON_INDENT))


def _parse_monthly_wellness(wellnesses: list, parsed_dir: Path, parsed_monthly_dir: Path):
    monthly_wellnesses = {}
    parsed_all_activities_file = parsed_monthly_dir / PARSED_ALL_ACTIVITIES_FILE
    parsed_all_sleep_file = parsed_monthly_dir / PARSED_ALL_SLEEP_FILE
    parsed_all_stats_file = parsed_monthly_dir / PARSED_ALL_STATS_FILE
    parsed_all_hrvs_file = parsed_monthly_dir / PARSED_ALL_HRVS_FILE
    new_activities = []
    new_sleeps = []
    new_stats = {}
    new_hrvs = []

    # create parsed monthly dir if missing
    if not parsed_monthly_dir.exists():
        _LOG.info("Creating missing parser directory: %s", parsed_monthly_dir)
        parsed_monthly_dir.mkdir(parents=True, exist_ok=True)

    # put all wellnesses in their month
    wellength = len(wellnesses)
    _LOG.info("Collecting %d files into aggregated data...", wellength)
    for wellness_file in wellnesses:
        wellness = WellnessPayload.model_validate_json(read_maybe_compressed_text(parsed_dir / wellness_file))
        # accumulate globals
        new_sleeps.extend(wellness.sleep)
        new_hrvs.extend(wellness.hrv)
        for activity in wellness.activity:
            new_activities.append(ActivityPayload(sessions=activity.sessions, extras=activity.extras))
        movement_fields = {"steps", "floors_up", "floors_down", "calories", "moderate_activity_minutes", "vigorous_activity_minutes"}
        movement_dict = {k: v for k, v in wellness.monitoring.model_dump().items() if k in movement_fields}
        merge_monitoring_payloads(new_stats, movement_dict)

        if (tr := wellness.time_range()) is None:
            continue
        start = tr.start - timedelta(days=8)
        end = tr.end + timedelta(days=8)
        months = {start.strftime(PARSED_MONTH_FILE_NAME), end.strftime(PARSED_MONTH_FILE_NAME)}
        for month in months:
            monthly_list = monthly_wellnesses.setdefault(month, {})
            merge_wellness_payloads(monthly_list, wellness.model_dump())

    # detect file for monthly parser
    for month, month_well in monthly_wellnesses.items():
        monthly_path = parsed_monthly_dir / Path(month + ".json.gz")

        # read existing monthly file
        if monthly_path.is_file():
            _LOG.info("Month %s file exists, thus added to parsed monthly cumulated file", month)
            parsed_prior = read_maybe_compressed_text(monthly_path)
            merge_wellness_payloads(month_well, WellnessPayload.model_validate_json(parsed_prior).model_dump())
        elif monthly_path.exists():
            raise ValueError(f"Path reserved for file '{monthly_path}' exists but as not a file!")

        # write to monthly file
        _LOG.info("Month %s parsed and written to file: %s", month, monthly_path)
        json = WellnessPayload.model_validate(month_well).model_dump_json(indent=JSON_INDENT)
        write_compressed(monthly_path, json)

    # read existing stats files
    parsed_all_sleeps_prior = WellnessPayload()
    if parsed_all_sleep_file.is_file():
        _LOG.info("Reading all sleep file: %s", parsed_all_sleep_file)
        parsed_all_sleeps_prior = WellnessPayload.model_validate_json(read_maybe_compressed_text(parsed_all_sleep_file))
    parsed_all_activities_prior = WellnessPayload()
    if parsed_all_activities_file.is_file():
        _LOG.info("Reading all activity file: %s", parsed_all_activities_file)
        parsed_all_activities_prior = WellnessPayload.model_validate_json(read_maybe_compressed_text(parsed_all_activities_file))
    parsed_all_stats_prior = WellnessPayload()
    if parsed_all_stats_file.is_file():
        _LOG.info("Reading all stats file: %s", parsed_all_stats_file)
        parsed_all_stats_prior = WellnessPayload.model_validate_json(read_maybe_compressed_text(parsed_all_stats_file))
    parsed_all_hrvs_prior = WellnessPayload()
    if parsed_all_hrvs_file.is_file():
        _LOG.info("Reading all hrv file: %s", parsed_all_hrvs_file)
        parsed_all_hrvs_prior = WellnessPayload.model_validate_json(read_maybe_compressed_text(parsed_all_hrvs_file))

    # merge prior with new
    sleep_wellness = WellnessPayload(sleep=new_sleeps).model_dump()
    merge_wellness_payloads(sleep_wellness, parsed_all_sleeps_prior.model_dump())
    activity_wellness = WellnessPayload(activity=new_activities).model_dump()
    merge_wellness_payloads(activity_wellness, parsed_all_activities_prior.model_dump())
    stats_wellness = WellnessPayload(monitoring=new_stats).model_dump()
    merge_wellness_payloads(stats_wellness, parsed_all_stats_prior.model_dump())
    hrv_wellness = WellnessPayload(hrv=new_hrvs).model_dump()
    merge_wellness_payloads(hrv_wellness, parsed_all_hrvs_prior.model_dump())
    # write into files
    _LOG.info("Writing into all sleep file: %s", parsed_all_sleep_file)
    write_compressed(parsed_all_sleep_file, WellnessPayload.model_validate(sleep_wellness).model_dump_json(indent=JSON_INDENT))
    _LOG.info("Writing into all activities file: %s", parsed_all_activities_file)
    write_compressed(parsed_all_activities_file, WellnessPayload.model_validate(activity_wellness).model_dump_json(indent=JSON_INDENT))
    _LOG.info("Writing into all stats file: %s", parsed_all_stats_file)
    write_compressed(parsed_all_stats_file, WellnessPayload.model_validate(stats_wellness).model_dump_json(indent=JSON_INDENT))
    _LOG.info("Writing into all hrvs file: %s", parsed_all_hrvs_file)
    write_compressed(parsed_all_hrvs_file, WellnessPayload.model_validate(hrv_wellness).model_dump_json(indent=JSON_INDENT))

    wellnesses.clear()


def _backup_update(src_dir: Path, dst_dir: Path, delete_src_dir: bool, mkdir: bool, operator, rewrite: bool):
    src_original_dir = src_dir / ORIGINAL_DIR
    dst_original_dir = dst_dir / ORIGINAL_DIR
    missing_dirs = [subdir for dir in DIRS if not (subdir := dst_original_dir / dir).is_dir()]
    if missing_dirs:
        if mkdir or Prompt._PROMPT.question(f"Do you want to create subdirectories in destination directory: {dst_original_dir}"):
            for dir in missing_dirs:
                dir.mkdir(parents=True, exist_ok=True)
        else:
            sys.exit(0)

    if (kioclient := shutil.which("kioclient")) and operator == "kioclient":
        _LOG.info("Operator 'kioclient' was picked and is avilable! Using it for fs operations!")

        result = subprocess.run([kioclient, "ls", src_dir], check=True, capture_output=True, text=True)
        if ORIGINAL_DIR not in result.stdout.splitlines():
            _LOG.warning("Directory '%s' is missing, falling back to using '%s' as root directory...", ORIGINAL_DIR, src_dir)
            src_original_dir = src_dir

        for directory in DIRS:
            count_missing = 0
            count_total = 0

            mtp_dir = f"{src_original_dir}/{directory}"
            dst_dir_sub = dst_original_dir / directory

            result = subprocess.run([kioclient, "ls", mtp_dir], capture_output=True, text=True, check=True)

            files = []
            for filename in result.stdout.splitlines():
                if not filename or filename == "." or filename == "..":
                    continue

                # accumulate files missing for directory
                count_total += 1
                dst_file = dst_dir_sub / filename
                if dst_file.is_file():
                    if rewrite:
                        dst_file.unlink()
                    else:
                        continue
                else:
                    count_missing += 1
                files.append(f"{mtp_dir}/{filename}")

            if files:
                _LOG.info("Copying %d files (%s were missing) from directory '%s'", len(files), count_missing, directory)
                subprocess.run([kioclient, "copy", *files, str(dst_dir_sub)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                _LOG.info("Nothing to copy from directory '%s'!", directory)
    else:
        if operator != "none":
            _LOG.warning("Operator '%s' is not available! Only local fs operations are supported!", operator)
        else:
            _LOG.info("Using only local fs operations since none operator was picked!")

        if not src_original_dir.is_dir():
            _LOG.warning("Directory '%s' is missing, falling back to using '%s' as root directory...", ORIGINAL_DIR, src_dir)
            src_original_dir = src_dir

        src_files = _find_files(src_original_dir)
        dst_files = _find_files(dst_original_dir)
        all_files = sorted(set(src_files) | set(dst_files))
        _LOG.info("Found %s files in total (%s -> %s)", len(all_files), len(src_files), len(dst_files))

        for i, f in enumerate(all_files, start=1):
            src_file = src_original_dir / f
            dst_file = dst_original_dir / f
            match (f in src_files, f in dst_files):
                case True, True:
                    if not cmp(src_file, dst_file, shallow=False):
                        _LOG.warning("File is present in both source and destination directory, but differs: %s", f)
                case True, False:
                    shutil.copy2(src_file, dst_file)
                    _LOG.debug("Copied file %s into %s", f, dst_original_dir)
                case False, True:
                    ...
                case False, False:
                    _LOG.error("File was removed whilst program was running")

        if delete_src_dir or Prompt._PROMPT.question(f"Do you want to delete '{src_dir}'"):
            shutil.rmtree(src_dir)
            _LOG.info("Purged Source directory (%s)!", src_dir)
