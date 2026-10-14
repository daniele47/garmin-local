import gzip
import logging
import sys
from pathlib import Path

JSON_INDENT = 4
DIRS = ["Activity", "Sleep", "HRVStatus", "Monitor"]
PARSED_DIR = ".parsed_files"
PARSED_MONTHLY_DIR = ".parsed_monthly"
PARSED_MONTH_FILE_NAME = "%Y_%m"
MONTHS_LIST_FILE = "months.json"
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
        _LOG.debug("Decompressing gzip compressed file: %s", path)
        return gzip.decompress(content)
    return content


def read_maybe_compressed_text(path: Path) -> str:
    return read_maybe_compressed_bytes(path).decode("utf-8")
