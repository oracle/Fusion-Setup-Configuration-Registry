#!/usr/bin/env python3
"""List Person subscriber choices, or mark model profile subscribers not applicable.

No network, credentials, configuration writes, or subscriber assignments occur.
For PERSON, the calling workflow acquires all pages through its declared
read-only resolver. Model profiles do not read or require a subscriber catalog.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path


SPEC = importlib.util.spec_from_file_location(
    "ptcs_subscriber_builder", Path(__file__).with_name("build_fsm_profile_type_section_zip.py")
)
assert SPEC and SPEC.loader
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subscriber-response", type=Path,
                        help="Required for PERSON: complete all-pages REST collection JSON with hasMore=false and offset 0 or omitted.")
    parser.add_argument("--target-profile-type-code", default="PERSON", type=str.upper,
                        choices=tuple(BUILDER.PROFILE_TYPES.values()),
                        help="Defaults to PERSON for compatibility; model profiles return not applicable without reading a catalog.")
    parser.add_argument("--content-type-id", type=int,
                        help="Selected template content type; options scoped to another content type are not selectable.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        payload = None
        if args.target_profile_type_code == "PERSON":
            BUILDER.require(args.subscriber_response is not None,
                            "--subscriber-response is required for PERSON subscriber choices.")
            payload = BUILDER._load_json(args.subscriber_response, "subscriber catalog response")
        result = BUILDER.subscriber_choices(payload, args.content_type_id,
                                            target_profile_type_code=args.target_profile_type_code)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (BUILDER.PreparationError, OSError, UnicodeError) as exc:
        print(json.dumps({
            "status": "blocked", "writes_performed": False, "execution_authorized": False,
            "failure_class": getattr(exc, "failure_class", "input_validation"),
            "message": str(exc),
            "recommended_action": "Obtain a complete, unambiguous subscriber collection through the declared read-only resolver, then list choices again. Do not select all subscribers automatically.",
        }, indent=2, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
