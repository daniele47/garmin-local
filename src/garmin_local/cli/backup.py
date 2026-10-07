import logging
import shutil
import sys
from filecmp import cmp
from pathlib import Path

from garmin_local.cli.prompt import Prompt

from ..errors import EmptyPayloadError
from ..parsers.garmin.wellness import parse_garmin_fit_into_payload_wellness

_LOG = logging.getLogger(__name__)
_DIRS = ["Activity", "Sleep", "HRVStatus", "Monitor"]
_PARSED_DIR = ".parsed"


def backup_update(args):
    _backup_update(Path(args.src), Path(args.dst), args.delete_src)
    if args.parse or Prompt._PROMPT.question(f"Do you want to parse '{args.dst}' files"):
        _backup_parse(Path(args.dst), args.clear)


def backup_parse(args):
    _backup_parse(Path(args.dir), args.clear)


def _find_files(base_dir: Path) -> list[Path]:
    files = []
    for directory in _DIRS:
        path = Path(base_dir) / directory
        if not path.is_dir():
            continue
        files.extend(file.relative_to(base_dir) for file in path.iterdir() if file.is_file())
    return files


def _backup_parse(src_dir: Path, clear_parsed: bool):
    parsed_dir = src_dir / Path(_PARSED_DIR)

    # find files to parse
    files = [i for i in _find_files(src_dir)]
    if len(files) == 0:
        _LOG.error("No file was found! Quitting...")
        sys.exit(1)

    # cleanup parsed if requested and create dir structure
    if clear_parsed:
        _LOG.info("Cleaning up parsed directory: %s", parsed_dir)
        shutil.rmtree(parsed_dir)
    for directory in _DIRS:
        subdir = parsed_dir / directory
        if not subdir.exists():
            _LOG.info("Creating missing parser directory: %s", subdir)
            subdir.mkdir(parents=True, exist_ok=True)

    # parse file by file, if parsed file is missing
    files_to_parse = ((src_dir / f, src_dir / _PARSED_DIR / Path(str(f) + ".json")) for f in _find_files(src_dir))
    files_to_parse = [(i, f) for (i, f) in files_to_parse if not f.exists()]
    nfiles_to_parse = len(files_to_parse)
    if len(files_to_parse) == 0:
        _LOG.info("All files are already parsed!")
    for i, (source_file, parsed_file) in enumerate(files_to_parse, start=1):
        parsed = None
        try:
            parsed = parse_garmin_fit_into_payload_wellness(source_file, validate=True)
            _LOG.debug("(%d/%d) Parsed file %s: OK!", i, nfiles_to_parse, source_file)
        except EmptyPayloadError as e:
            _LOG.warning("(%d/%d) Failed to parse file %s: %s", i, nfiles_to_parse, source_file, e)
        if parsed is None:
            parsed_file.write_text("{}")
        else:
            for activity in parsed.activity:
                activity.derive_missing()
            parsed_file.write_text(parsed.model_dump_json(indent=2))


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
