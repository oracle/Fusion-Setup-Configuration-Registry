"""Local-only compatibility preparer; Service Types REST submission is retired."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[6]
TASK_CODE = "PJF_MANAGE_SERVICE_TYPES"


class RetiredSubmission(ValueError):
    """A historical caller attempted the retired task-local write path."""


RETIRED = ("Service Types REST submission is retired. Hand the validated original "
           "native FSM package and task findings to core.data-loader's documented "
           "workflow; its target, validation, preview, approval and readback gates apply.")


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate JSON property")
            result[key] = value
        return result

    def invalid(_):
        raise ValueError("Non-finite JSON number")

    value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                       parse_constant=invalid, parse_float=invalid)
    if not isinstance(value, dict) or not value:
        raise ValueError("Expected a nonempty JSON object")
    return value


def wire_bytes(body):
    return json.dumps(body, allow_nan=False).encode("utf-8")


def prepare_body(source, output):
    """Retain local comparison preparation; output never authorizes submission."""
    destination = Path(output).resolve()
    if destination.is_relative_to(ROOT):
        raise ValueError("Prepared raw body must be private outside the repository")
    raw = wire_bytes(strict_json(Path(source).read_bytes()))
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    with os.fdopen(os.open(destination, flags, 0o600), "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return hashlib.sha256(raw).hexdigest()


def dispatch(*args, **kwargs):
    """Fail before reading approval/body/properties or reserving any attempt."""
    raise RetiredSubmission(RETIRED)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prepare = sub.add_parser("prepare", help="Local comparison bytes only; no submission")
    prepare.add_argument("--source", required=True)
    prepare.add_argument("--output", required=True)
    sub.add_parser("submit", help="Retired; never executes an external operation")
    args, extra = parser.parse_known_args(argv)
    if args.command == "submit":
        print(RETIRED, file=sys.stderr)
        return 1
    if extra:
        parser.error("Unexpected preparation argument")
    try:
        print(prepare_body(args.source, args.output))
        return 0
    except (ValueError, OSError):
        print("Local preparation stopped; no submission was attempted", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
