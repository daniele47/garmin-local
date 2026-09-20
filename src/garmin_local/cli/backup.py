import json
import logging
import shutil
from filecmp import cmp
from pathlib import Path

from .parse import _parse_wellness

_DIRS = ["Activity", "Sleep", "HRVStatus", "Monitor"]
_LOG = logging.getLogger(__name__)
_WELLNESS_FILE = "wellness.json"
_METADATA_FILE = "metadata.json"


def backup_update(args):
    _backup_update(args.src, args.dst, args.delete_src)
    if args.parse:
        _backup_parse(args.dst)


def backup_parse(args):
    _backup_parse(args.dir)


def _backup_parse(src_dir: str):
    src_dir_path = Path(src_dir)
    metadata_file = src_dir_path / _METADATA_FILE
    wellness_file = src_dir_path / _WELLNESS_FILE
    parsed_files = []

    # load metadata file
    if metadata_file.exists():
        try:
            parsed_files = json.loads(metadata_file.read_text())["parsed_files"]
            _LOG.info(f"Loading already parsed files from {metadata_file}")
        except Exception:
            _LOG.warning(f"Skipping invalid metadata file: {metadata_file}")

    # load into wellness json file
    found_files = [str(i) for i in _find_files(src_dir)]
    files = [str(src_dir_path / Path(i)) for i in sorted(set(found_files) - set(parsed_files))]
    _parse_wellness(files, merge_file=str(wellness_file), into_file=str(wellness_file))

    # overwrite metadata file
    parsed_files = [str(i) for i in sorted(found_files)]
    metadata_file.write_text(json.dumps({"parsed_files": parsed_files}))
    _LOG.info(f"Overwriting metadata file ({metadata_file}) with {len(parsed_files)} parsed files ({len(files)} are new)")


def _find_files(base_dir: str, dirs=_DIRS):
    files = []
    for directory in dirs:
        path = Path(base_dir) / directory
        if not path.is_dir():
            continue
        files.extend(file.relative_to(base_dir) for file in path.iterdir() if file.is_file())
    return files


def _backup_update(src_dir: str, dst_dir: str, delete_src_dir: bool):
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

    if delete_src_dir:
        answer = input(f"Are you sure you want to delete '{src_dir}'? [y/n] ")
        if answer == "y":
            shutil.rmtree(src_dir)
            _LOG.info("Purged Source directory (%s)!", src_dir)
