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
    _backup_update(Path(args.src), Path(args.dst), args.delete_src)
    if args.parse or input(f"Do you want to parse '{args.dst}' into wellness json file? [y/n] ") == "y":
        _backup_parse(Path(args.dst), args.all)


def backup_parse(args):
    _backup_parse(Path(args.dir), args.all)


def _find_files(base_dir: Path) -> list[Path]:
    files = []
    for directory in _DIRS:
        path = Path(base_dir) / directory
        if not path.is_dir():
            continue
        files.extend(file.relative_to(base_dir) for file in path.iterdir() if file.is_file())
    return files


def _backup_parse(src_dir: Path, parse_all: bool):
    metadata_file = src_dir / Path(_METADATA_FILE)
    wellness_file = src_dir / Path(_WELLNESS_FILE)
    parsed_files = []

    # load metadata file
    if not parse_all and metadata_file.exists():
        try:
            parsed_files = [Path(i) for i in json.loads(metadata_file.read_text())["parsed_files"]]
            _LOG.info(f"Loading already parsed files from {metadata_file}")
        except Exception:  # noqa
            _LOG.warning(f"Skipping invalid metadata file: {metadata_file}")

    # load into wellness json file
    found_files = [i for i in _find_files(src_dir)]
    files = [src_dir / i for i in sorted(set(found_files) - set(parsed_files))]
    if parse_all:
        _parse_wellness(files, into_file=wellness_file, derive_missing=True)
    else:
        _parse_wellness(files, merge_file=wellness_file, into_file=wellness_file, derive_missing=True)

    # overwrite metadata file
    parsed_files = [str(i) for i in sorted(found_files)]
    metadata_file.write_text(json.dumps({"parsed_files": parsed_files}))
    _LOG.info(f"Overwriting metadata file ({metadata_file}) with {len(parsed_files)} parsed files ({len(files)} are new)")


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

    if delete_src_dir or input(f"Do you want to delete '{src_dir}'? [y/n] ") == "y":
        shutil.rmtree(src_dir)
        _LOG.info("Purged Source directory (%s)!", src_dir)
