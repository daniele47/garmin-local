import argparse
from pathlib import Path

from .backup import backup_parse, backup_update
from .course import create_course, create_gpx, validate_courses
from .dump import dump_raw, dump_wellness
from .parse import parse_wellness
from .prompt import Prompt
from .utils import setup_logging


def main():
    parser = argparse.ArgumentParser(description="Tool to manage and visualize garmin device data")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # global flags
    parser.add_argument("-v", "--verbose", action="count", default=0, help="show verbose output")
    parser.add_argument("-q", "--quiet", action="store_true", help="suppress logging output")
    parser.add_argument("-y", "--assume-yes", action="store_true", help="auto answer yes to prompts")
    parser.add_argument("-n", "--assume-no", action="store_true", help="auto answer no to prompts")

    # command 'dump-raw'
    dump_raw_praser = subparsers.add_parser("dump_raw", help="dump raw fit files content", aliases=["dr"])
    dump_raw_praser.add_argument("filename", help="path to the files to parse", default=None, nargs="+")
    dump_raw_praser.set_defaults(func=dump_raw, command="dump_raw")

    # command 'dump-welness'
    dump_wellness_parser = subparsers.add_parser("dump_wellness", help="dump parsed welllness fit files content", aliases=["dw"])
    dump_wellness_parser.add_argument("filename", help="path to the files to parse", default=None, nargs="+")
    dump_wellness_parser.add_argument("-o", "--file-output", help="output parsed json to file")
    dump_wellness_parser.add_argument("-d", "--derive-missing", help="derive missing data where possible", action="store_true")
    dump_wellness_parser.set_defaults(func=dump_wellness, command="dump_wellness")

    # command 'parse-wellness'
    parse_wellness_parser = subparsers.add_parser("parse-wellness", help="parse wellness json files into one", aliases=["pw"])
    parse_wellness_parser.add_argument("filename", help="path to the files to parse", default=None, nargs="+")
    parse_wellness_parser.add_argument("-o", "--file-output", help="output parsed json to file")
    parse_wellness_parser.add_argument("-d", "--derive-missing", help="derive missing data where possible", action="store_true")
    parse_wellness_parser.set_defaults(func=parse_wellness, command="parse_wellness")

    # command 'validate-course-uniqueness'
    validate_course_parser = subparsers.add_parser("validate-courses", help="validate all course files specified", aliases=["vc"])
    validate_course_parser.add_argument("src", help="path to file/directories to check", nargs="+")
    validate_course_parser.add_argument("-r", "--rewrite", help="rewrite fit course files not unique serial number", action="store_true")
    validate_course_parser.set_defaults(func=validate_courses, command="validate_courses")

    # command 'create-course'
    create_course_parser = subparsers.add_parser("create-course", help="generate course fit file", aliases=["cc"])
    create_course_parser.add_argument("src", help="path to the files/directories to parse", nargs="+")
    create_course_parser.add_argument("-r", "--replace", help="replace gpx files with fit files entirely", action="store_true")
    create_course_parser.add_argument("-o", "--overwrite", help="overwrite already existing fit files", action="store_true")
    create_course_parser.add_argument("-d", "--dst-dir", help="specify a destination directory", default=None)
    create_course_parser.add_argument("--sport", default="cycling", help="sport of the course")
    create_course_parser.add_argument("--sub-sport", default="gravel_cycling", help="sub-sport of the course")
    create_course_parser.add_argument("--name", default=None, help="name of the course")
    create_course_parser.add_argument("--avg-speed", type=float, default=20.0, help="average speed for the course in km/h")
    create_course_parser.set_defaults(func=create_course, command="create_course")

    # command 'create-gpx'
    create_gpx_parser = subparsers.add_parser("create-gpx", help="generate course gpx file", aliases=["cg"])
    create_gpx_parser.add_argument("src", help="path to the files/directories to parse", nargs="+")
    create_gpx_parser.add_argument("-r", "--replace", help="replace fit files with gpx files entirely", action="store_true")
    create_gpx_parser.add_argument("-o", "--overwrite", help="overwrite already existing gpx files", action="store_true")
    create_gpx_parser.add_argument("-d", "--dst-dir", help="specify a destination directory", default=None)
    create_gpx_parser.set_defaults(func=create_gpx, command="create_gpx")

    # command 'backup-update'
    backup_update_parser = subparsers.add_parser("backup-update", help="update backup directory with new data", aliases=["bu"])
    backup_update_parser.add_argument("src", help="path to the source directory")
    backup_update_parser.add_argument("dst", help="path to the destination directory")
    backup_update_parser.add_argument(
        "-o", "--operator", help="pick which client to use to copy from src", choices=["kioclient", "none"], default="kioclient"
    )
    backup_update_parser.add_argument("-r", "--rewrite", help="copy even files that are already present", action="store_true")
    backup_update_parser.add_argument("-m", "--mkdir", help="create destionation directiories without prompting", action="store_true")
    backup_update_parser.add_argument("-d", "--delete-src", help="delete source directory", action="store_true")
    backup_update_parser.add_argument("-p", "--parse", help="parse files in destination directory", action="store_true")
    backup_update_parser.add_argument("-c", "--clear", help="clear parsed files", action="store_true")
    backup_update_parser.add_argument("-C", "--clear-aggregated", help="clear aggregated data", action="store_true")
    backup_update_parser.add_argument("-f", "--skip-files", help="do not parse files", action="store_true")
    backup_update_parser.add_argument("-a", "--skip-aggregated", help="do not parse aggregated files", action="store_true")
    backup_update_parser.set_defaults(func=backup_update, command="backup_update")

    # command 'backup-parse'
    backup_parse_parser = subparsers.add_parser("backup-parse", help="parse wellness files inside a directory", aliases=["bp"])
    backup_parse_parser.add_argument("dir", help="path to the backup directory")
    backup_parse_parser.add_argument("-c", "--clear", help="clear parsed files", action="store_true")
    backup_parse_parser.add_argument("-C", "--clear-aggregated", help="clear aggregated data", action="store_true")
    backup_parse_parser.add_argument("-f", "--skip-files", help="do not parse files", action="store_true")
    backup_parse_parser.add_argument("-a", "--skip-aggregated", help="do not parse aggregated files", action="store_true")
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
        case "create_course":
            for src in args.src:
                if not (f := Path(src)).is_file() and not f.is_dir():
                    create_course_parser.error(f"Source is not a file nor a directory: {f}")
            if (d := args.dst_dir) and d is not None and not Path(d).is_dir():
                create_course_parser.error(f"Destination is not a directory: {d}")
        case "create_gpx":
            for src in args.src:
                if not (f := Path(src)).is_file() and not f.is_dir():
                    create_gpx_parser.error(f"Source is not a file nor a directory: {f}")
            if (d := args.dst_dir) and d is not None and not Path(d).is_dir():
                create_gpx_parser.error(f"Destination is not a directory: {d}")
        case "validate_course":
            for src in args.src:
                if not (f := Path(src)).is_file() and not f.is_dir():
                    validate_course_parser.error(f"Source is not a file nor a directory: {f}")
        case "backup_update":
            if not (f := Path(args.dst)) and f.is_dir():
                backup_update_parser.error(f"Not a directory: {f}")
            if Path(args.src).resolve() == Path(args.dst).resolve():
                backup_update_parser.error("Source and Destination directories cannot be the same")
            if args.clear and args.clear_aggregated:
                backup_update_parser.error("--clear and --clear-aggregated are conflicting flags!")
        case "backup_parse":
            if not Path(args.dir).is_dir():
                backup_parse_parser.error(f"Not a dir: {args.dir}")
            if args.clear and args.clear_aggregated:
                backup_parse_parser.error("--clear and --clear-aggregated are conflicting flags!")
        case "dump_raw":
            for i, f in enumerate(args.filename, start=1):
                file = Path(f)
                if not file.is_file():
                    dump_raw_praser.error(f"Not a file (arg {i}): {f}")
        case "dump_wellness":
            for i, f in enumerate(args.filename, start=1):
                file = Path(f)
                if not file.is_file():
                    dump_wellness_parser.error(f"Not a file (arg {i}): {f}")

    # initialize prompt
    Prompt._PROMPT = Prompt(args.assume_yes, args.assume_no)

    # enable logging
    if not args.quiet:
        setup_logging(args.verbose)

    # execute based on parsed args
    args.func(args)


if __name__ == "__main__":
    main()
