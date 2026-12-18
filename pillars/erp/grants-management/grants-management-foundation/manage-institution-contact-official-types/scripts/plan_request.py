#!/usr/bin/env python3
"""Bind this task's offline planner to its fixed Standard Lookup."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from grants_lookup_plan import GrantsLookupPlanner

planner = GrantsLookupPlanner("ORA_GMS_OFFICIAL_TYPE")


if __name__ == "__main__":
    raise SystemExit(planner.main())
