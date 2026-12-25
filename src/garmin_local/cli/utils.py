import gzip
import io
import logging
import sys
from functools import cache
from pathlib import Path

import reverse_geocoder as rg

if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    # hacky patch to include files in pyinstaller binary
    TOP_DIR = Path(sys._MEIPASS)
else:
    TOP_DIR = Path(__file__).parent.parent.parent.parent
JSON_INDENT = 4
DIRS = ["Activity", "Sleep", "HRVStatus", "Monitor"]
ACTIVITY_DIRS = [DIRS[0]]
ORIGINAL_DIR = "original_files"
PARSED_DIR = "parsed_files"
PARSED_AGGREGATED = "parsed_aggregated"
PARSED_MONTH_FILE_NAME = "%Y_%m"
PARSED_MONTH_METADATA_FILE = "metadata.json.gz"
PARSED_ALL_ACTIVITIES_FILE = "all_activities.json.gz"
PARSED_ALL_SLEEP_FILE = "all_sleeps.json.gz"
PARSED_ALL_STATS_FILE = "all_stats.json.gz"
PARSED_ALL_HRVS_FILE = "all_hrvs.json.gz"
DATA_DIR = "data"
CITY_DB_FILE = "rg_cities1000.csv.gz"
CITY_DB_PATH = TOP_DIR / DATA_DIR / CITY_DB_FILE

_LOG = logging.getLogger(__name__)


def setup_logging(verbosity: int) -> None:
    levels = [logging.INFO, logging.DEBUG]
    logging.basicConfig(
        level=levels[min(verbosity, len(levels) - 1)],
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stderr,
    )


@cache
def _geo() -> rg.RGeocoder:
    _LOG.info("Setting up reverse geocoder database...")
    return rg.RGeocoder(mode=2, verbose=True, stream=io.StringIO(read_maybe_compressed_text(CITY_DB_PATH)))


def query_reverse_geocoder(coordinates, cache: tuple[list[tuple], list[dict]] | None = None):
    if not coordinates:
        return []
    if cache is None:
        return _geo().query(coordinates)
    cached_coords, cached_results = cache
    cache_dict = dict(zip(cached_coords, cached_results))
    missing = list(dict.fromkeys(c for c in coordinates if c not in cache_dict))
    if missing:
        cache_dict.update(zip(missing, _geo().query(missing)))
    return [cache_dict[c] for c in coordinates]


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


def json_handler(json, output_file):
    if output_file is None:
        print(json)
    else:
        _LOG.info("Writing to output file (%s) ...", output_file)
        output_file.write_text(json)
