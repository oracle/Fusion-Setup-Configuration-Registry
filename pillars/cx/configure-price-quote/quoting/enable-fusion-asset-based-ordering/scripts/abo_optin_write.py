#!/usr/bin/env python3
"""Keep the approved shared opt-in writer interactive and its result structured.

The coordinator supplies its validated profile through an inherited pipe. The
existing shared workflow owns authentication, the update and its reports.
"""

from contextlib import redirect_stdout
import json
import sys

from abo_cli import InteractiveConsole
from cpq_rest_transport import CORE_ROOT

sys.path.insert(0, str(CORE_ROOT / "shared/implementation-planning/fsm-set-optin/fsm-set-optin-features/scripts"))
from set_optin_feature import parse_args, run_set_optin  # noqa: E402


def run():
    args = parse_args()
    console = InteractiveConsole()
    try:
        with redirect_stdout(console):
            code = run_set_optin(args)
        decoder = json.JSONDecoder()
        output = console.getvalue()
        for start, character in enumerate(output):
            if character != "{":
                continue
            try:
                result, end = decoder.raw_decode(output[start:])
            except json.JSONDecodeError:
                continue
            if not output[start + end:].strip() and isinstance(result, dict):
                return code, result
    except Exception:
        # Exceptions may include raw provider bodies or profile values.
        pass
    return 1, {"ok": False, "message": "The shared opt-in result could not be confirmed; reconcile before retrying."}


if __name__ == "__main__":
    code, result = run()
    print(json.dumps(result))
    raise SystemExit(code)
