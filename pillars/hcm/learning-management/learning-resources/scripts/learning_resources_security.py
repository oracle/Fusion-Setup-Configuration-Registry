"""Stable Learning Resources security entry point.

Temporary implementation is isolated behind _implementation(). Replace that
binding with the HCM foundation adapter when its evidence contract is verified.
Resource workflows must not import the temporary implementation directly.
"""
import importlib
from pathlib import Path
import sys


def _implementation():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    return importlib.import_module("learning_resources_data_role_access")


def assess_existing_access(**kwargs):
    """Return v1 scope evidence from fresh login-derived functional evidence."""
    return _implementation().assess_existing_access(**kwargs)


def main(argv=None):
    """Return roleAccess/dataRoleAccess evidence; no security or resource writes."""
    return _implementation().main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
