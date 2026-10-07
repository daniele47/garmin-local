import gzip
import logging
from pathlib import Path

from ..api.wellness import WellnessPayload, merge_wellness_payloads
from .globals import JSON_INDENT

_LOG = logging.getLogger(__name__)


def parse_wellness(args):
    into_file = None if args.file_output is None else Path(args.file_output)

    # accumulate into wellness dict
    parsed_wellness = {}
    nfiles = len(args.filename)
    for i, file in enumerate(args.filename, start=1):
        path = Path(file)
        if _is_gzip_file(path):
            _LOG.info("Decompressing file saved as gzip")
            with gzip.open(path, "rt", encoding="utf-8") as f:
                content = f.read()
        else:
            content = path.read_text()
        merge_wellness_payloads(parsed_wellness, WellnessPayload.model_validate_json(content).model_dump())
        _LOG.debug("(%d/%d) Parsed json file: %s", i, nfiles, file)

    # validate final result
    parsed_wellness = WellnessPayload.model_validate(parsed_wellness)

    # derive missing if requested
    if args.derive_missing:
        for activity in parsed_wellness.activity:
            activity.derive_missing()

    # output parsed result to stdout or file
    if into_file is None:
        json = parsed_wellness.model_dump_json(indent=JSON_INDENT)
        print(json)
    else:
        _LOG.info("Writing to output file (%s) ...", into_file)
        json = parsed_wellness.model_dump_json()
        into_file.write_text(json)


def _is_gzip_file(path: Path) -> bool:
    with open(path, "rb") as f:
        return f.read(2) == b"\x1f\x8b"
