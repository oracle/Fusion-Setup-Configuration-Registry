"""Compatibility entrypoint for local REST body preparation; never submits."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
from prepare_priority_request import normalize, open_native_directory, read_request, require_secure_file_io


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    prepare = subs.add_parser("prepare")
    prepare.add_argument("--source", required=True)
    prepare.add_argument("--output", required=True)
    subs.add_parser("submit", help="Retired: delegate to Apps Common Lookups")
    args, extra = parser.parse_known_args()
    if args.command == "submit":
        parser.error("Task-local submission is retired. Use Apps Common Lookups (core.fusion-api.apps-common.lookups) and its documented shared-client workflow after current preview, approval and baseline checks.")
    if extra:
        parser.error("Unexpected preparation argument")
    body = normalize({"operation": "create", "channel": "rest", "records": [read_request(args.source)]})["records"][0]["body"]
    payload = json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8")
    require_secure_file_io()
    requested = Path(args.output)
    if not requested.name or ".." in requested.parts:
        raise ValueError("Select a new private output file without path traversal")
    output = requested.parent.resolve(strict=True) / requested.name
    repository = Path(__file__).resolve().parents[6]
    if output.is_relative_to(repository):
        raise ValueError("Raw REST bodies must remain private outside the repository")
    with open_native_directory(output.parent) as directory:
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        with os.fdopen(os.open(output.name, flags, 0o600, dir_fd=directory), "wb") as stream:
            stream.write(payload)
    print(json.dumps({"sha256": hashlib.sha256(payload).hexdigest(), "status": "prepared_not_approved"}))


if __name__ == "__main__":
    main()
