#!/usr/bin/env python3
"""Persist an immediate, non-executing Manage Sales Index invocation prompt."""

import argparse
import fcntl
import json
import os
import stat
import uuid
from pathlib import Path

from build_sales_assignment_package import open_parent, project_root_for


RELATIVE = Path("artifacts/pillars/cx/sales/sales-catalog-and-products/manage-sales-functional-area-catalog/current/index-invocation-prompt.json")


def nonblank(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be nonblank text")
    return value.strip()


def existing_prompt(directory: int) -> os.stat_result | None:
    try:
        entry = os.stat(RELATIVE.name, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(entry.st_mode):
        raise ValueError("prompt must be a regular non-symlink file")
    return entry


def write_prompt(root: Path, prompt: dict, replace: bool) -> None:
    name = RELATIVE.name
    with open_parent(root, RELATIVE, create=True) as directory:
        if replace:
            # The parent stays stable across renames. Closing its descriptor releases the lock.
            try:
                fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise ValueError("prompt replacement in progress; review the saved prompt before retrying") from exc
        existing = existing_prompt(directory)
        if existing is not None and not replace:
            raise ValueError("prompt already exists; require --replace-after-confirmation")

        temporary = f".{name}.{uuid.uuid4().hex}.tmp"
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(prompt, handle, indent=2)
                handle.write("\n")

            if existing is None:
                # A concurrent publisher keeps its prompt, even if replacement was requested.
                try:
                    os.link(temporary, name, src_dir_fd=directory, dst_dir_fd=directory)
                except FileExistsError as exc:
                    raise ValueError("prompt appeared during staging; review it before replacement") from exc
            else:
                current = existing_prompt(directory)
                if current is None or not os.path.samestat(existing, current):
                    raise ValueError("prompt changed during staging; review it before replacement")
                os.replace(temporary, name, src_dir_fd=directory, dst_dir_fd=directory)
                temporary = None
        finally:
            if temporary is not None:
                os.unlink(temporary, dir_fd=directory)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--import-reference", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--catalog-code")
    parser.add_argument("--replace-after-confirmation", action="store_true")
    args = parser.parse_args()
    root = project_root_for(args.project_root)
    prompt = {
        "schema_version": "1.0",
        "status": "catalog_assignment_import_accepted",
        "target_fusion_environment": nonblank(args.environment, "environment"),
        "import_reference": nonblank(args.import_reference, "import_reference"),
        "catalog_code": args.catalog_code.strip() if args.catalog_code and args.catalog_code.strip() else None,
        "message": "The Sales catalog-assignment import has started. You can now invoke Manage Sales Index for Item and/or Catalog indexing in the same Fusion environment. The catalog association has not yet been verified.",
        "next_action": "Invoke Manage Sales Index separately when indexing is desired; this prompt does not start it.",
    }
    write_prompt(root, prompt, args.replace_after_confirmation)
    print(json.dumps({"status": prompt["status"], "prompt": str(RELATIVE)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
