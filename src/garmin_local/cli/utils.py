import gzip
import logging
import sys
from pathlib import Path

JSON_INDENT = 4
DIRS = ["Activity", "Sleep", "HRVStatus", "Monitor"]
PARSED_DIR = ".parsed_files"
PARSED_MONTHLY_DIR = ".parsed_monthly"
PARSED_MONTH_FILE_NAME = "%Y_%m"
PARSED_MONTH_METADATA_FILE = "metadata.json.gz"
PARSED_ACTIVITY_FILE = "all_activities.json.gz"
GUI_DIR = "gui"

_LOG = logging.getLogger(__name__)


def setup_logging(verbosity: int) -> None:
    levels = [logging.INFO, logging.DEBUG]
    logging.basicConfig(
        level=levels[min(verbosity, len(levels) - 1)],
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stderr,
    )


def read_maybe_compressed_bytes(path: Path) -> bytes:
    content = path.read_bytes()
    if content[:2] == b"\x1f\x8b":
        return gzip.decompress(content)
    return content


def read_maybe_compressed_text(path: Path) -> str:
    return read_maybe_compressed_bytes(path).decode("utf-8")


def write_compressed(path: Path, content: str | bytes):
    if isinstance(content, str):
        content = content.encode("utf-8")
    path.write_bytes(gzip.compress(content, mtime=0, compresslevel=9))
