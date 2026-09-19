import argparse

from .parse import parse_file, parse_wellness

_TYPES = ["activity", "hrv", "monitoring", "sleep", "wellness", "course", "gpx"]


def main():
    parser = argparse.ArgumentParser(description="Tool to manage and visualize garmin device data")
    subparsers = parser.add_subparsers(required=True)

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
    if getattr(args, "file_inplace", False) and (args.file_merge or args.file_output):
        parser.error("--file-inplace cannot be combined with --file-merge or --file-output")

    # execute based on parsed args
    args.func(args)


if __name__ == "__main__":
    main()
