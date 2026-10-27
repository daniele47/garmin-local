import logging
import shutil
import sys
from datetime import timedelta
from filecmp import cmp
from json import dumps, loads
from pathlib import Path

from garmin_local.api.fit.activity import ActivityPayload
from garmin_local.utils.compute import coords_into_svg_breadcumb

from ..api.fit.wellness import WellnessPayload, merge_wellness_payloads
from ..cli.prompt import Prompt
from ..parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness
from .utils import *

_LOG = logging.getLogger(__name__)


def backup_update(args):
    _backup_update(Path(args.src), Path(args.dst), args.delete_src)
    if args.parse or Prompt._PROMPT.question(f"Do you want to parse '{args.dst}' files"):
        _backup_parse(Path(args.dst), args.clear, args.clear_aggregated, args.only_files, args.only_aggregated)


def backup_parse(args):
    _backup_parse(Path(args.dir), args.clear, args.clear_aggregated, args.only_files, args.only_aggregated)


def _find_files(base_dir: Path, dirs=DIRS) -> list[Path]:
    files = []
    for directory in dirs:
        path = Path(base_dir) / directory
        if not path.is_dir():
            continue
        files.extend(file.relative_to(base_dir) for file in path.iterdir() if file.is_file())
    return files


def _backup_parse(src_dir: Path, clear_parsed: bool, clear_parsed_monthly: bool, only_files: bool, only_aggregated: bool):
    parsed_dir = src_dir / Path(PARSED_DIR)
    parsed_monthly_dir = src_dir / Path(PARSED_AGGREGATED)
    parsed_month_metadata_file = parsed_monthly_dir / PARSED_MONTH_METADATA_FILE

    if not only_files and not only_aggregated:
        only_files = True
        only_aggregated = True

    # find files to parse
    files = [i for i in _find_files(src_dir)]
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
    files_to_parse = ((src_dir / f, parsed_dir / Path(str(f) + ".json.gz")) for f in _find_files(src_dir))
    files_to_parse = [(i, f) for (i, f) in files_to_parse if not f.exists()]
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
                activity.derive_missing()
            if not parsed_file.is_file():
                data = parsed.model_dump_json(indent=JSON_INDENT) + "\n"
                write_compressed(parsed_file, data)

    # (1) parse files to cumulate into monthly wellness
    CHUNK_SIZE = 1000
    already_parsed = []
    collected_monthly = []
    collected_allact = []
    if parsed_month_metadata_file.is_file():
        try:
            already_parsed = loads(read_maybe_compressed_text(parsed_month_metadata_file))["collected_files_monthly"]
            _LOG.info("Loading already parsed file names from '%s'...", parsed_month_metadata_file)
        except Exception as e:
            _LOG.warn("Ignored invalid metadata file (%s) for error: '%s'", parsed_month_metadata_file, e)
    files_to_parse = sorted(set(_find_files(parsed_dir)) - {Path(f) for f in already_parsed})
    nfiles_to_parse = len(files_to_parse)
    if not only_files:
        _LOG.info("Not parsing files, as specified via flag!")
    elif nfiles_to_parse > 0:
        for i in range(0, nfiles_to_parse, CHUNK_SIZE):
            to_parse = files_to_parse[i : i + CHUNK_SIZE]
            _parse_monthly_wellness(to_parse, parsed_dir, parsed_monthly_dir)
    else:
        _LOG.info("All files are already collected!")
    collected_monthly = sorted({str(s) for s in already_parsed} | {str(s) for s in files_to_parse})

    # (2) parse all_activities
    already_parsed = []
    if parsed_month_metadata_file.is_file():
        try:
            already_parsed = loads(read_maybe_compressed_text(parsed_month_metadata_file))["collected_files_all_activities"]
            _LOG.info("Loading already parsed file names from '%s'...", parsed_month_metadata_file)
        except Exception as e:
            _LOG.warn("Ignored invalid metadata file (%s) for error: '%s'", parsed_month_metadata_file, e)
    files_to_parse = sorted(set(_find_files(parsed_dir, dirs=ACTIVITY_DIRS)) - {Path(f) for f in already_parsed})
    nfiles_to_parse = len(files_to_parse)
    if not only_aggregated:
        _LOG.info("Not parsing aggregated files, as specified via flag!")
    elif nfiles_to_parse > 0:
        for i in range(0, nfiles_to_parse, CHUNK_SIZE):
            to_parse = files_to_parse[i : i + CHUNK_SIZE]
            _parse_all_activities(to_parse, parsed_dir, parsed_monthly_dir)
    else:
        _LOG.info("All files are already collected!")
    collected_allact = sorted({str(s) for s in already_parsed} | {str(s) for s in files_to_parse})

    # write metadata json file
    json_metadata = {
        "collected_files_monthly": collected_monthly,
        "collected_files_all_activities": collected_allact,
    }
    write_compressed(parsed_month_metadata_file, dumps(json_metadata, indent=JSON_INDENT))


def _parse_all_activities(wellnesses: list, parsed_dir: Path, parsed_monthly_dir: Path):
    activities_file = parsed_monthly_dir / PARSED_ACTIVITY_FILE

    wellength = len(wellnesses)
    _LOG.info("Collecting %d files into all activities data...", wellength)

    # parse all activities file
    all_activities = []
    if activities_file.is_file():
        all_activities = WellnessPayload.model_validate_json(read_maybe_compressed_text(activities_file)).activity
        _LOG.info("Current '%s' all activities file was parsed (%d activities found)!", activities_file, len(all_activities))

    # parse all wellness files
    coords = []
    dups = 0
    new = 0
    for wellness_file in wellnesses:
        wellness = WellnessPayload.model_validate_json(read_maybe_compressed_text(parsed_dir / wellness_file))
        for activity in wellness.activity:
            if activity.time_range().start in (i.time_range().start for i in all_activities):
                dups += 1
                continue
            new += 1
            extra_name = "-".join(session.sport for session in activity.sessions)
            act_coords = []
            first_coord_found = False
            for point in activity.points.values():
                if point.latitude is not None and point.longitude is not None:
                    act_coords.append([point.longitude, point.latitude])
                    if not first_coord_found:
                        coords.append((point.latitude, point.longitude))
                        first_coord_found = True
            svg_breadcumb = coords_into_svg_breadcumb(act_coords)
            all_activities.append(ActivityPayload(sessions=activity.sessions, extras={"name": extra_name, "svg_breadcumbs": svg_breadcumb}))
    filtered_coords = [i for i in coords if i is not None]
    _LOG.info("Querying %d coordinates to get closest cities...", len(filtered_coords))
    cities = query_reverse_geocoder(filtered_coords) if filtered_coords else []

    # set activity names (a mix of city + sport)
    i = -1
    for city in cities:
        i += 1
        if coords[i] is None:
            continue
        all_activities[i].extras.name = f"{city['name']} ({city['cc']}) {all_activities[i].extras.name}"

    # update all activities file
    model_activities = WellnessPayload(activity=all_activities)
    _LOG.info(
        "Updated '%s' all activities file (%d activities total, %d new, %d duplicates)!", activities_file, len(model_activities.activity), new, dups
    )
    write_compressed(activities_file, model_activities.model_dump_json(indent=JSON_INDENT))


def _parse_monthly_wellness(wellnesses: list, parsed_dir: Path, parsed_monthly_dir: Path):
    monthly_wellnesses = {}

    # create parsed monthly dir if missing
    if not parsed_monthly_dir.exists():
        _LOG.info("Creating missing parser directory: %s", parsed_monthly_dir)
        parsed_monthly_dir.mkdir(parents=True, exist_ok=True)

    # put all wellnesses in their month
    wellength = len(wellnesses)
    _LOG.info("Collecting %d files into monthly data...", wellength)
    for wellness_file in wellnesses:
        wellness = WellnessPayload.model_validate_json(read_maybe_compressed_text(parsed_dir / wellness_file))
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

    wellnesses.clear()


def _backup_update(src_dir: Path, dst_dir: Path, delete_src_dir: bool):
    src_files = _find_files(src_dir)
    dst_files = _find_files(dst_dir)
    all_files = sorted(set(src_files) | set(dst_files))
    _LOG.info("Found %s files in total (%s -> %s)", len(all_files), len(src_files), len(dst_files))

    for i, f in enumerate(all_files, start=1):
        src_file = src_dir / f
        dst_file = dst_dir / f
        match (f in src_files, f in dst_files):
            case True, True:
                if not cmp(src_file, dst_file, shallow=False):
                    _LOG.warning("File is present in both source and destination directory, but differs: %s", f)
            case True, False:
                dst_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, dst_file)
                _LOG.debug("Copied file %s into %s", f, dst_dir)
            case False, True:
                ...
            case False, False:
                _LOG.error("File was removed whilst program was running")

    if delete_src_dir or Prompt._PROMPT.question(f"Do you want to delete '{src_dir}'"):
        shutil.rmtree(src_dir)
        _LOG.info("Purged Source directory (%s)!", src_dir)
