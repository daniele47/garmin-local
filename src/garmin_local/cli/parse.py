import logging
from pathlib import Path

from ..api.fit.wellness import WellnessPayload, merge_wellness_payloads
from .utils import JSON_INDENT, read_maybe_compressed_text

_LOG = logging.getLogger(__name__)


def _json_handler(json, output_file):
    if output_file is None:
        print(json)
    else:
        _LOG.info("Writing to output file (%s) ...", output_file)
        output_file.write_text(json)


def parse_wellness(args):
    into_file = None if args.file_output is None else Path(args.file_output)

    # accumulate into wellness dict
    parsed_wellness = {}
    nfiles = len(args.filename)
    _LOG.info("Collecting %d files...", nfiles)
    for i, file in enumerate(args.filename, start=1):
        content = read_maybe_compressed_text(Path(file))
        merge_wellness_payloads(parsed_wellness, WellnessPayload.model_validate_json(content).model_dump())
        _LOG.debug("(%d/%d) Parsed json file: %s", i, nfiles, file)

    # validate final result
    parsed_wellness = WellnessPayload.model_validate(parsed_wellness)

    # derive missing if requested
    if args.derive_missing:
        for activity in parsed_wellness.activity:
            activity.derive_missing()

    # output parsed result to stdout or file
    json = parsed_wellness.model_dump_json(indent=JSON_INDENT)
    _json_handler(json, into_file)


def parse_file(args): 
    into_file = None if args.file_output is None else Path(args.file_output)
