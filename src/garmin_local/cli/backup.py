import gzip
import logging
import shutil
import sys
from datetime import timedelta
from filecmp import cmp
from json import dumps, loads
from pathlib import Path

from ..api.fit.wellness import WellnessPayload, merge_wellness_payloads
from ..cli.prompt import Prompt
from ..parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness
from .utils import DIRS, JSON_INDENT, MONTHS_LIST_FILE, PARSED_DIR, PARSED_MONTH_FILE_NAME, PARSED_MONTHLY_DIR, read_maybe_compressed_text

_LOG = logging.getLogger(__name__)


def backup_update(args):
    _backup_update(Path(args.src), Path(args.dst), args.delete_src)
    if args.parse or Prompt._PROMPT.question(f"Do you want to parse '{args.dst}' files"):
        _backup_parse(Path(args.dst), args.clear, args.clear_months)


def backup_parse(args):
    _backup_parse(Path(args.dir), args.clear, args.clear_months)


def _find_files(base_dir: Path) -> list[Path]:
    files = []
    for directory in DIRS:
        path = Path(base_dir) / directory
        if not path.is_dir():
            continue
        files.extend(file.relative_to(base_dir) for file in path.iterdir() if file.is_file())
    return files


def _backup_parse(src_dir: Path, clear_parsed: bool, clear_parsed_monthly: bool):
    parsed_dir = src_dir / Path(PARSED_DIR)
    parsed_monthly_dir = src_dir / Path(PARSED_MONTHLY_DIR)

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
    for directory in DIRS:
        subdir = parsed_dir / directory
        if not subdir.exists():
            _LOG.info("Creating missing parser directory: %s", subdir)
            subdir.mkdir(parents=True, exist_ok=True)

    # parse file by file, if parsed file is missing
    cumulated_wellnesses = []
    files_to_parse = ((src_dir / f, src_dir / PARSED_DIR / Path(str(f) + ".json.gz")) for f in _find_files(src_dir))
    files_to_parse = [(i, f) for (i, f) in files_to_parse if clear_parsed_monthly or not f.exists()]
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
            cumulated_wellnesses.append((source_file, parsed))
            _LOG.debug("(%d/%d) Parsed file: %s", i, nfiles_to_parse, source_file)
            if len(cumulated_wellnesses) >= 250:
                _parse_monthly_wellness(cumulated_wellnesses, parsed_monthly_dir)
            for activity in parsed.activity:
                activity.derive_missing()
            if not parsed_file.is_file():
                data = parsed.model_dump_json(indent=JSON_INDENT) + "\n"
                parsed_file.write_bytes(gzip.compress(data.encode("utf-8"), mtime=0, compresslevel=9))
        _parse_monthly_wellness(cumulated_wellnesses, parsed_monthly_dir)


def _parse_monthly_wellness(wellnesses: list, parsed_monthly_dir: Path):
    months_file = parsed_monthly_dir / MONTHS_LIST_FILE
    monthly_wellnesses = {}

    # create parsed monthly dir if missing
    if not parsed_monthly_dir.exists():
        _LOG.info("Creating missing parser directory: %s", parsed_monthly_dir)
        parsed_monthly_dir.mkdir(parents=True, exist_ok=True)

    # put all wellnesses in their month
    wellength = len(wellnesses)
    for i, (fname, wellness) in enumerate(wellnesses, start=1):
        if (tr := wellness.time_range()) is None:
            continue
        start = tr.start - timedelta(days=1)
        end = tr.end + timedelta(days=1)
        months = {start.strftime(PARSED_MONTH_FILE_NAME), end.strftime(PARSED_MONTH_FILE_NAME)}
        _LOG.debug("(%d/%d) Adding to months %s, file: %s", i, wellength, ", ".join(sorted(months)), fname)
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
        monthly_path.write_bytes(gzip.compress(json.encode("utf-8"), mtime=0, compresslevel=9))

    # update months.json metadata file
    _LOG.info("Updating file with list of months (%s)...", months_file)
    months = set(monthly_wellnesses.keys())
    if months_file.is_file():
        prev_months = loads(months_file.read_text(encoding="utf-8"))
        months.update(prev_months["months"])
    months_file.write_text(dumps({"months": sorted(months)}))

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
