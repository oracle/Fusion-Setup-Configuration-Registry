#!/usr/bin/env python3
"""Verify the approved Fusion user and hand the receipt-rule load to Data Loader."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from urllib.parse import urlencode


TASK_CODE = "EXM_MANAGE_RECEIPT_AND_NOTIFICATION_RULES"
SELF_DETAILS_PATH = "/hcmRestApi/resources/11.13.18.05/selfDetails"


def _approval_matches(envelope: object, preflight: dict, username: str) -> bool:
    if not isinstance(envelope, dict):
        return False
    preview, approval = envelope.get("preview"), envelope.get("approval")
    if not isinstance(preview, dict) or not isinstance(approval, dict):
        return False
    final_data = preview.get("finalData")
    binding = preview.get("runbookBinding")
    return (
        approval.get("approved") is True
        and preview.get("taskCode") == approval.get("taskCode") == TASK_CODE
        and preview.get("executionRoute") == approval.get("executionRoute") == "data-loader"
        and isinstance(binding, dict) and bool(binding) and approval.get("runbookBinding") == binding
        and preflight.get("taskRouted") is True
        and preflight.get("sourceType") == "FSM"
        and isinstance(final_data, dict)
        and final_data.get("expectedFusionUser") == username
        and isinstance(preflight.get("archiveSha256"), str)
        and final_data.get("archiveSha256") == preflight["archiveSha256"]
    )


def _submit(args: argparse.Namespace, loader) -> int:
    preflight = loader.load_preflight_envelope(args.approved_preflight_envelope)
    envelope = json.loads(args.task_validation_envelope.read_text(encoding="utf-8"))
    username = args.approved_fusion_user
    if not username or username != username.strip() or not username.isprintable():
        raise ValueError("Provide the exact Fusion username confirmed in the import approval.")
    if not _approval_matches(envelope, preflight, username):
        raise ValueError("The receipt-rule preview, approval, archive digest, and approved Fusion username must match.")

    config = loader.read_config(args.properties, force_login=args.force_login)
    if (
        (preflight.get("host"), preflight.get("environment")) != (config["host"], config["environment"])
        or preflight.get("runID") != loader.metadata.read_run_id(args.run_config)
    ):
        raise ValueError("The selected environment and Run Book must match the approved Data Loader preflight.")

    try:
        bearer = config["auth"].token()
        if not isinstance(bearer, str) or not bearer.strip():
            raise ValueError("Fusion did not return a bearer.")
        auth = loader.metadata.OAuthSession(config["auth"].properties, explicit_access_token=bearer)
        query = urlencode({"onlyData": "true", "fields": "Username", "limit": 2})
        details = loader.metadata.request_json(
            f"{config['host']}{SELF_DETAILS_PATH}?{query}",
            auth,
            stage="authentication",
            refresh_http_statuses=frozenset(),
        )
    except (loader.DataLoadError, OSError, RuntimeError, ValueError):
        raise ValueError("Unable to verify the signed-in Fusion user. Check access and sign in as the approved user.") from None
    items = details.get("items") if isinstance(details, dict) else None
    if (
        not isinstance(items, list)
        or len(items) != 1
        or details.get("hasMore") is not False
        or not isinstance(items[0], dict)
        or items[0].get("Username") != username
    ):
        raise ValueError("Fusion Self Details did not confirm the approved user. Sign in as that user before retrying.")

    # Pass the verified bearer in-process so it never appears in shell arguments.
    # Data Loader uses an explicit bearer for upload and initiation and cannot refresh it.
    return loader.main([
        "--approved-preflight-envelope", str(args.approved_preflight_envelope),
        "--task-validation-envelope", str(args.task_validation_envelope),
        "--properties", str(args.properties),
        "--run-config", str(args.run_config),
        "--approve-upload", f"--access-token={bearer}",
    ])


def main(argv: list[str] | None = None) -> int:
    # Anchor imports to the governed scripts in this checkout.
    scripts = Path(__file__).resolve().parents[6] / "core/data-loader/scripts"
    sys.path.insert(0, str(scripts))
    import upload_and_initiate as loader

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-preflight-envelope", type=Path, required=True)
    parser.add_argument("--task-validation-envelope", type=Path, required=True)
    parser.add_argument("--approved-fusion-user", required=True)
    parser.add_argument("--properties", type=Path, default=loader.DEFAULT_CONFIG)
    parser.add_argument("--run-config", type=Path, default=loader.DEFAULT_RUN_CONFIG)
    parser.add_argument("--approve-upload", action="store_true", required=True)
    parser.add_argument("--force-login", action="store_true")
    args = parser.parse_args(argv)
    try:
        return _submit(args, loader)
    except (loader.DataLoadError, OSError, ValueError) as error:
        print(f"Receipt-rule submission stopped: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
