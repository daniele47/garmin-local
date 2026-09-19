import argparse
import logging
import sys

from .parse import parse_file, parse_wellness

_TYPES = ["activity", "hrv", "monitoring", "sleep", "wellness", "course", "gpx"]


def setup_logging(verbosity: int) -> None:
    levels = [logging.WARNING, logging.INFO, logging.DEBUG]
    logging.basicConfig(
        level=levels[min(verbosity, len(levels) - 1)],
        format="%(message)s",
        stream=sys.stderr,
    )


def main():
    parser = argparse.ArgumentParser(description="Tool to manage and visualize garmin device data")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # verbosity
    parser.add_argument("-v", "--verbose", action="count", default=0)

    # command 'parse'
    parse_parser = subparsers.add_parser("parse", help="Parse a file")
    parse_parser.add_argument("filename", help="Path to the file to parse", default=None)
    parse_parser.add_argument("-t", "--type", help="Type of file to parse", choices=_TYPES, required=True)
    parse_parser.add_argument("-o", "--file-output", help="Output parsed json to file")
    parse_parser.set_defaults(func=parse_file)

    # command 'parse-wellness'
    wellness_parser = subparsers.add_parser("parse-wellness", help="Parse wellness data")
    wellness_parser.add_argument("filenames", help="Path to the wellness files to parse", nargs="+", default=None)
    wellness_parser.add_argument("-m", "--file-merge", help="Merge json file with loaded files")
    wellness_parser.add_argument("-o", "--file-output", help="Output parse json to file")
    wellness_parser.add_argument("-i", "--file-inplace", help="shortcut for -m FILE -o FILE")
    wellness_parser.set_defaults(func=parse_wellness)

    # parse args
    args = parser.parse_args()

    # conlicting option
    if args.command == "parse-wellness" and args.file_inplace and (args.file_merge or args.file_output):
        parser.error("--file-inplace cannot be combined with --file-merge or --file-output")

    # enable logging
    setup_logging(args.verbose)

    # execute based on parsed args
    args.func(args)


if __name__ == "__main__":
    main()
