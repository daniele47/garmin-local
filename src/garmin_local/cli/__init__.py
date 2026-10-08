import argparse
import gzip
import logging
import sys
from pathlib import Path

from .backup import backup_parse, backup_update
from .parse import parse_wellness
from .prompt import Prompt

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


def main():
    parser = argparse.ArgumentParser(description="Tool to manage and visualize garmin device data")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # global flags
    parser.add_argument("-v", "--verbose", action="count", default=0, help="show verbose output")
    parser.add_argument("-y", "--assume-yes", action="store_true", help="auto answer yes to prompts")
    parser.add_argument("-n", "--assume-no", action="store_true", help="auto answer no to prompts")

    # command 'parse-wellness'
    parse_wellness_parser = subparsers.add_parser("parse-wellness", help="parse wellness json files into one", aliases=["pw"])
    parse_wellness_parser.add_argument("filename", help="path to the files to parse", default=None, nargs="+")
    parse_wellness_parser.add_argument("-o", "--file-output", help="output parsed json to file")
    parse_wellness_parser.add_argument("-d", "--derive-missing", help="derive missing data where possible", action="store_true")
    parse_wellness_parser.set_defaults(func=parse_wellness, command="parse_wellness")

    # command 'backup-update'
    backup_update_parser = subparsers.add_parser("backup-update", help="update backup directory with new data", aliases=["bu"])
    backup_update_parser.add_argument("src", help="path to the source directory")
    backup_update_parser.add_argument("dst", help="path to the destination directory")
    backup_update_parser.add_argument("-d", "--delete-src", help="delete source directory", action="store_true")
    backup_update_parser.add_argument("-p", "--parse", help="parse files in destination directory", action="store_true")
    backup_update_parser.add_argument("-c", "--clear", help="clear parsed files", action="store_true")
    backup_update_parser.set_defaults(func=backup_update, command="backup_update")

    # command 'backup-parse'
    backup_parse_parser = subparsers.add_parser("backup-parse", help="parse wellness files inside a directory", aliases=["bp"])
    backup_parse_parser.add_argument("dir", help="path to the backup directory")
    backup_parse_parser.add_argument("-c", "--clear", help="clear parsed files", action="store_true")
    backup_parse_parser.set_defaults(func=backup_parse, command="backup_parse")

    # parse args
    args = parser.parse_args()

    # checks on parsed parameters
    if args.assume_yes and args.assume_no:
        parser.error("assume-yes and assume-no flags cannot be present togheter")
    match args.command:
        case "parse_wellness":
            for i, f in enumerate(args.filename, start=1):
                file = Path(f)
                if not file.is_file():
                    parse_wellness_parser.error(f"Not a file (arg {i}): {f}")
        case "backup_update":
            for f in (Path(args.src), Path(args.dst)):
                if not f.is_dir():
                    backup_update_parser.error(f"Not a directory: {f}")
            if Path(args.src).resolve() == Path(args.dst).resolve():
                backup_update_parser.error("Source and Destination directories cannot be the same")
        case "backup_parse":
            if not Path(args.dir).is_dir():
                backup_parse_parser.error(f"Not a dir: {args.dir}")

    # initialize prompt
    Prompt._PROMPT = Prompt(args.assume_yes, args.assume_no)

    # enable logging
    setup_logging(args.verbose)

    # execute based on parsed args
    args.func(args)


if __name__ == "__main__":
    main()
