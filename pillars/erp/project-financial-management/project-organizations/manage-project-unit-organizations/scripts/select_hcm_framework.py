#!/usr/bin/env python3
"""Select the REST framework header from a saved HCM version catalog."""

import argparse
import json
from pathlib import Path
import re


RELEASE = "11.13.18.05"


def version(value):
    if type(value) is int and value > 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]+", value) and int(value) > 0:
        return int(value)
    raise ValueError("Framework versions must be positive integers")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path, help="Saved HCM resource catalog JSON")
    args = parser.parse_args()
    try:
        catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
        items = catalog.get("items") if isinstance(catalog, dict) else None
        if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
            raise ValueError("Expected an HCM resource catalog with an items array")
        matches = [item for item in items if item.get("version") == RELEASE]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one catalog entry for {RELEASE}")
        extension = matches[0].get("adf:extension")
        if not isinstance(extension, dict):
            raise ValueError("Catalog entry is missing adf:extension")
        default = version(extension.get("defaultFrameworkVersion"))
        allowed_values = extension.get("allowedFrameworkVersions")
        if not isinstance(allowed_values, list):
            raise ValueError("Catalog entry is missing allowedFrameworkVersions array")
        allowed = {version(value) for value in allowed_values}
        if default not in allowed:
            raise ValueError("Default framework version is not in the allowed list")
        compatible = [value for value in allowed if value >= 2]
        if not compatible:
            raise ValueError("No advertised framework version supports expanded q expressions")
        selected = default if default >= 2 else min(compatible)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps({"resource_release": RELEASE, "framework_version": selected,
                      "header": f"REST-Framework-Version={selected}"}))


if __name__ == "__main__":
    main()
