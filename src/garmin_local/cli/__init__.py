import argparse
import logging
import sys
from pathlib import Path

from .backup import backup_parse, backup_update
from .parse import parse_file

_TYPES = [
    "activity",
    "hrv",
    "monitoring",
    "sleep",
    "wellness",
    "gpx",
    "json",
    "json-activity",
    "json-hrv",
    "json-monitoring",
    "json-sleep",
    "json-wellness",
]


def setup_logging(verbosity: int) -> None:
    levels = [logging.INFO, logging.DEBUG]
    logging.basicConfig(
        level=levels[min(verbosity, len(levels) - 1)],
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stderr,
    )


def main():
    parser = argparse.ArgumentParser(description="Tool to manage and visualize garmin device data")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # verbosity
    parser.add_argument("-v", "--verbose", action="count", default=0, help="show verbose output")

    # command 'parse'
    parse_parser = subparsers.add_parser("parse", help="parse a file", aliases=["p"])
    parse_parser.add_argument("filename", help="path to the file to parse", default=None)
    parse_parser.add_argument("-t", "--type", help="type of file to parse", choices=_TYPES)
    parse_parser.add_argument("-o", "--file-output", help="output parsed json to file")
    parse_parser.add_argument("-d", "--derive-missing", help="derive missing data where possible", action="store_true")
    parse_parser.set_defaults(func=parse_file, command="parse")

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
    match args.command:
        case "parse":
            if not Path(args.filename).is_file():
                parse_parser.error(f"Not a file: {args.filename}")
        case "backup_update":
            for f in (Path(args.src), Path(args.dst)):
                if not f.is_dir():
                    backup_update_parser.error(f"Not a directory: {f}")
            if Path(args.src).resolve() == Path(args.dst).resolve():
                backup_update_parser.error("Source and Destination directories cannot be the same")
        case "backup_parse":
            if not Path(args.dir).is_dir():
                parse_parser.error(f"Not a dir: {args.dir}")

    # enable logging
    setup_logging(args.verbose)

    # execute based on parsed args
    args.func(args)


if __name__ == "__main__":
    main()
