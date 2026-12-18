#!/usr/bin/env python3
"""Isolate Core's CPQ CLI and translate its result for the ABO workflow.

No HTTP or OAuth implementation lives here. Core's public entry point owns
the complete request. A private, short-lived output file separates its response
from interactive login prompts; only the business result reaches stdout.
"""

from __future__ import annotations

import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import re
import sys
import tempfile

from cpq_rest_service import add_connection_arguments
from abo_cli import InteractiveConsole, profile_pipe
from cpq_rest_transport import (
    CORE_ROOT, CpqConfigurationError, CpqResponseError,
    OAuthOptions, _decode_json_object, properties_fingerprint,
    safe_provider_error_details, validate_abo_read_path, validate_cpq_base_url,
    validate_cpq_read_options,
)
from fusion_auth import FusionHttpError, read_properties

sys.path.insert(0, str(CORE_ROOT / "core/fusion-api/rest-api-client/scripts"))
from fusion_cpq_rest_client import main as core_cpq_main  # noqa: E402


def run() -> tuple[int, dict]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("endpoint")
    parser.add_argument("--expected-profile", required=True)
    add_connection_arguments(parser)
    args = parser.parse_args()
    original_argv = sys.argv
    try:
        path = validate_abo_read_path(args.endpoint)
        properties_path = Path(args.properties)
        properties = read_properties(properties_path)
        if properties_fingerprint(properties) != args.expected_profile:
            raise CpqConfigurationError("The selected profile changed after workflow preflight.")
        # Enforce ABO's target/CLI boundary even when this child is called directly.
        # Required OAuth properties, scope mapping and trust belong to Core.
        validate_cpq_base_url(properties.get("restBaseUrl", ""))
        validate_cpq_read_options(properties, timeout=args.timeout,
            oauth_options=OAuthOptions(auth_code=args.auth_code, code_verifier=args.code_verifier))
        command = ["fusion_cpq_rest_client.py", "/cpq" + path, "--method", "GET",
                   "--properties", str(properties_path), "--timeout", str(args.timeout),
                   "--callback-timeout", str(args.callback_timeout)]
        for flag, value in (("--token-cache", args.token_cache), ("--auth-code", args.auth_code),
                            ("--redirect-url", args.redirect_url)):
            if value is not None:
                command.extend([flag, value])
        if args.no_open_browser:
            command.append("--no-open-browser")
        if args.force_login:
            command.append("--force-login")
        # The directory is mode 0700; precreate the file as 0600. No credentials
        # or profile copies are written. Response bytes are removed on every exit.
        with tempfile.TemporaryDirectory(prefix="abo-core-read-") as directory:
            output = Path(directory) / "response.json"
            output.touch(mode=0o600)
            console = InteractiveConsole()
            with profile_pipe(properties) as (profile_path, _):
                command[command.index("--properties") + 1] = profile_path
                sys.argv = [*command, "--output", str(output)]
                with redirect_stdout(console):
                    exit_code = core_cpq_main()
            statuses = re.findall(r"^HTTP ([0-9]{3})$", console.getvalue(), re.MULTILINE)
            if exit_code != 0 or len(statuses) != 1:
                raise CpqResponseError("Core did not return an unambiguous success status.")
            status = int(statuses[0])
            if not 200 <= status < 300:
                raise CpqResponseError("Core did not return a successful status.")
            payload = _decode_json_object(output.read_bytes(), method="GET", path=path)
        return 0, {"kind": "success", "status": status, "payload": payload}
    except FusionHttpError as exc:
        message, code = safe_provider_error_details(exc.body)
        return 1, {"kind": "http_error", "status": exc.status_code, "message": message, "code": code}
    except (CpqConfigurationError, ValueError):
        return 1, {"kind": "configuration_error"}
    except CpqResponseError:
        return 1, {"kind": "response_error"}
    except Exception:
        # Core errors can contain raw URLs, profile lines or provider bodies.
        # Never forward exception text/tracebacks to workflow output.
        return 1, {"kind": "transport_error"}
    finally:
        sys.argv = original_argv


if __name__ == "__main__":
    result_code, result = run()
    print(json.dumps(result))
    raise SystemExit(result_code)
