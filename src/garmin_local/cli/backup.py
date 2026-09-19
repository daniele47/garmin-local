import logging
from pathlib import Path
import sys

_DIRS = ["Activity", "Sleep", "HRVStatus", "Monitor"]
_LOG = logging.getLogger(__name__)


def _find_files(base_dir: str, dirs=_DIRS):
    files = []
    for directory in dirs:
        path = Path(base_dir) / directory
        if not path.is_dir():
            continue
        files.extend(file.relative_to(base_dir) for file in path.iterdir() if file.is_file())
    return files


def backup_update(args):
    _backup_update(args.src, args.dst)


def _backup_update(src_dir: str, dst_dir: str):
    src_files = _find_files(src_dir)
    dst_files = _find_files(dst_dir)
    all_files = sorted(set(src_files) | set(dst_files))
    _LOG.info("Found %s files in total (%s -> %s)", len(all_files), len(src_files), len(dst_files))
    for f in all_files:
        src_file = src_dir / f
        dst_file = dst_dir / f
        print(f"{f}\t\t({f in src_files}:{f in dst_files})")
