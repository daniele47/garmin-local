import logging
import shutil
from filecmp import cmp
from pathlib import Path

_DIRS = ["Activity", "Sleep", "HRVStatus", "Monitor"]
_LOG = logging.getLogger(__name__)
_METADATA_FILE = "metadata.json"


def backup_update(args):
    _backup_update(args.src, args.dst, args.delete_src)
    if args.parse:
        _backup_parse(args.dst)


def backup_parse(args):
    _backup_parse(args.dir)


def _backup_parse(directory: str):
    print("WIP")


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
