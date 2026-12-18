#!/usr/bin/env python3
"""Plan/capture declared Financial Plan Types GET evidence through the existing core CLI."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from financial_lovs import TYPES
from qualify_export_evidence import REPOSITORY, contained
from evidence_io import read_evidence, write_evidence, new_evidence, new_evidence_directory
from validate_import import ContractError, origin, require

BASE = "/fscmRestApi/resources/11.13.18.05/"
LOOKUPS = set(TYPES.values()) | {
    "PJF_DISPLAY_FACTOR",
    "PJO_RATE_DRV_DATE_TYPE",
    "PJO_BDGT_RATE_DRV_DATE_TYPE",
    "PJO_FCST_RATE_DRV_DATE_TYPE",
}
READERS = {
    "sets": ("setIdSetsLOV", ("SetCode", "SetName", "Description")),
    "displayFactors": (
        "standardLookups/PJF_DISPLAY_FACTOR/child/lookupCodes",
        ("LookupCode", "Meaning"),
    ),
    "conversionTypes": (
        "currencyConversionTypesLOV",
        ("ConversionTypeId", "UserConversionType", "Description"),
    ),
    "currencies": (
        "currenciesLOV",
        (
            "CurrencyCode",
            "Name",
            "Description",
            "EnabledFlag",
            "StartDateActive",
            "EndDateActive",
            "CurrencyFlag",
        ),
    ),
    "languages": (
        "languagesLOV",
        ("LanguageCode", "InstalledFlag", "ActivationStatus"),
    ),
}
PAGE_LIMIT = 500
MAX_PAGES = 100


class ReaderError(ContractError):
    def __init__(self, code, failure_class, *, http_status=None, correlation_id=None):
        super().__init__(code)
        self.failure_class = failure_class
        self.http_status = (
            http_status
            if type(http_status) is int and 100 <= http_status <= 599
            else None
        )
        # Accept a separately supplied identifier only; never mine raw stderr/payloads.
        self.correlation_id = (
            correlation_id
            if isinstance(correlation_id, str)
            and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", correlation_id)
            and not re.search(
                r"(?i)bearer|password|secret|private.?key|access.?token", correlation_id
            )
            else None
        )


def utc_now():
    return datetime.now(timezone.utc)


def digest(value):
    return hashlib.sha256(
        json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()
    ).hexdigest()


def reader_spec(key):
    if key in READERS:
        route, fields = READERS[key]
        return BASE + route, fields
    if key.startswith("lookup:") and key[7:] in LOOKUPS:
        return BASE + "standardLookups/" + key[7:] + "/child/lookupCodes", (
            "LookupCode",
            "Meaning",
        )
    raise ContractError("UNDECLARED_LOOKUP_READER")


def capture_lookup_bundle(
    context, readers, environment, max_age_seconds, request_page, *, clock=utc_now
):
    """Orchestrate the declared core reader; injected request_page exists for offline testing."""
    env = origin(environment)
    require(
        isinstance(context, dict) and isinstance(context.get("receipts", {}), dict),
        "INVALID_REFERENCE_CONTEXT",
    )
    require(
        not context.get("environment") or origin(context["environment"]) == env,
        "REFERENCE_TARGET_MISMATCH",
    )
    require(
        type(max_age_seconds) is int and max_age_seconds > 0,
        "EXPLICIT_POSITIVE_FRESHNESS_REQUIRED",
    )
    require(
        isinstance(readers, list)
        and bool(readers)
        and all(isinstance(x, str) for x in readers)
        and len(set(readers)) == len(readers),
        "LOOKUP_READER_LIST_REQUIRED",
    )
    specs = [
        (key, *reader_spec(key)) for key in readers
    ]  # Entire allowlist preflight before any call.
    bundle = {
        **context,
        "environment": env,
        "receipts": dict(context.get("receipts", {})),
    }
    audits = dict(context.get("lookupAcquisition", {}))
    for key, route, fields in specs:
        pages, observations, offset, codes = [], [], 0, set()
        total_bytes = 0
        for page_index in range(MAX_PAGES):
            started = clock()
            require(
                isinstance(started, datetime) and started.tzinfo is not None,
                "LOOKUP_CLOCK_INVALID",
            )
            try:
                status, raw = request_page(env, route, offset, key, page_index)
            except ReaderError as error:
                error.request_details = dict(
                    environment=env,
                    reader=key,
                    route=route,
                    method="GET",
                    offset=offset,
                    requestStartedAt=started.isoformat(),
                )
                raise
            completed = clock()
            require(
                isinstance(completed, datetime)
                and completed.tzinfo is not None
                and completed >= started,
                "LOOKUP_CLOCK_INVALID",
            )
            require(
                not observations
                or started
                >= datetime.fromisoformat(observations[-1]["responseObservedAt"]),
                "LOOKUP_CLOCK_INVALID",
            )
            require(
                status == 200 and isinstance(raw, bytes), "LOOKUP_HTTP_200_REQUIRED"
            )
            total_bytes += len(raw)
            require(total_bytes <= 32 * 1024 * 1024, "LOOKUP_RESPONSE_LIMIT")
            try:
                page = json.loads(raw.decode("utf-8-sig"))
            except (ValueError, UnicodeError):
                raise ContractError("LOOKUP_RESPONSE_JSON_INVALID") from None
            require(
                isinstance(page, dict) and isinstance(page.get("items"), list),
                "LOOKUP_PAGE_INVALID",
            )
            require(
                type(page.get("count")) is int
                and page["count"] == len(page["items"])
                and type(page.get("offset")) is int
                and page["offset"] == offset
                and type(page.get("hasMore")) is bool
                and (bool(page["items"]) or not page["hasMore"]),
                "LOOKUP_PAGINATION_INCOMPLETE",
            )
            for row in page["items"]:
                require(
                    isinstance(row, dict) and all(field in row for field in fields),
                    "LOOKUP_RESPONSE_FIELDS_MISSING",
                )
                code = row[fields[0]]
                require(
                    isinstance(code, str) and bool(code) and code not in codes,
                    "LOOKUP_IDENTITY_INVALID_OR_DUPLICATE",
                )
                codes.add(code)
                if "Meaning" in fields:
                    require(
                        isinstance(row["Meaning"], str) and bool(row["Meaning"]),
                        "LOOKUP_RESPONSE_FIELDS_MISSING",
                    )
            observations.append(
                dict(
                    offset=offset,
                    httpStatus=status,
                    requestStartedAt=started.isoformat(),
                    responseObservedAt=completed.isoformat(),
                    responseBytesSha256=hashlib.sha256(raw).hexdigest(),
                )
            )
            pages.append(page)
            if not page["hasMore"]:
                break
            offset += len(page["items"])
        else:
            raise ContractError("LOOKUP_PAGINATION_LIMIT")
        captured = datetime.fromisoformat(observations[0]["requestStartedAt"])
        require(
            (completed - captured).total_seconds() <= max_age_seconds,
            "LOOKUP_EVIDENCE_EXPIRED_DURING_CAPTURE",
        )
        bundle[key] = dict(route=route, pages=pages)
        bundle["receipts"][key] = dict(
            environment=env,
            capturedAt=captured.isoformat(),
            maxAgeSeconds=max_age_seconds,
            responseSha256=digest(pages),
        )
        audits[key] = dict(
            route=route,
            method="GET",
            client="core/fusion-api/rest-api-client/scripts/fusion_rest_client.py",
            query=dict(onlyData="true", limit=PAGE_LIMIT),
            pages=observations,
            captureTimeBasis="first_request_start_conservative",
            collectionCompletedAt=completed.isoformat(),
        )
    bundle["lookupAcquisition"] = audits
    return bundle


def core_page_reader(directory, properties):
    """Keep authentication, target binding, HTTP and auth retry in the existing core CLI."""
    require(isinstance(properties, (str, Path)) and bool(str(properties).strip()),
            "SELECTED_CONNECTION_PROFILE_REQUIRED")

    def read(env, route, offset, key, page_index):
        safe_key = re.sub(r"[^A-Za-z0-9_-]", "_", key)
        output = directory / (safe_key + "-" + str(page_index) + ".json")
        require(not output.exists(), "OUTPUT_ALREADY_EXISTS")
        command = [
            sys.executable,
            "-B",
            str(
                REPOSITORY
                / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"
            ),
            env + route,
            "--properties",
            str(properties),
            "--method",
            "GET",
            "--service",
            "standard",
            "--token-cache",
            "auto",
            "--no-open-browser",
            "--callback-timeout",
            "30",
            "--timeout",
            "30",
            "--query",
            "onlyData=true",
            "--query",
            "limit=" + str(PAGE_LIMIT),
            "--query",
            "offset=" + str(offset),
            "--output",
            str(output),
        ]
        try:
            with new_evidence(output) as destination:
                # Pin the exact output inode, rather than letting the provider
                # reopen a replaceable project path after our preflight.
                options = {}
                if os.name != "nt":
                    command[-1] = "/dev/fd/" + str(destination.fileno())
                    options["pass_fds"] = (destination.fileno(),)
                result = subprocess.run(
                    command, capture_output=True, text=True, timeout=60, cwd=REPOSITORY, **options
                )
                destination.seek(0)
                raw = destination.read(16 * 1024 * 1024 + 1)
                require(len(raw) <= 16 * 1024 * 1024, "LOOKUP_PAGE_SIZE_LIMIT")
        except subprocess.TimeoutExpired:
            raise ReaderError(
                "CORE_LOOKUP_REQUEST_TIMEOUT", "process_timeout"
            ) from None
        # Do not persist or print client stderr, authentication prompts, headers or response bodies.
        if result.returncode != 0:
            statuses = re.findall(r"HTTP (\d{3})", result.stderr)
            status = int(statuses[0]) if statuses else None
            kind = (
                "auth_expired_or_invalid"
                if status == 401
                else (
                    "authorization_or_privilege"
                    if status == 403
                    else (
                        "fusion_api_error"
                        if status is not None
                        else "transport_or_environment"
                    )
                )
            )
            raise ReaderError("CORE_LOOKUP_REQUEST_FAILED", kind, http_status=status)
        statuses = re.findall(r"^HTTP (\d{3})$", result.stdout, flags=re.MULTILINE)
        require(len(statuses) == 1 and statuses[0] == "200", "LOOKUP_HTTP_200_REQUIRED")
        require(bool(raw), "CORE_LOOKUP_RESPONSE_MISSING")
        return 200, raw

    return read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--properties", required=True,
                        help="The same selected Core connection properties file used for this import; forwarded unchanged on every lookup page.")
    parser.add_argument("--reader", action="append", required=True)
    parser.add_argument("--max-age-seconds", type=int, required=True)
    parser.add_argument("--context", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--execute",
        action="store_true",
        help="Perform only the declared GET acquisition step after its workflow prerequisites.",
    )
    mode.add_argument(
        "--dry-run",
        action="store_true",
        help="Plan only; no HTTP requests or files (also the default).",
    )
    args = parser.parse_args()
    directory = None
    created_directory = False
    try:
        require(
            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.project_id),
            "UNSAFE_PROJECT_ID",
        )
        project = REPOSITORY / "project" / args.project_id
        require(not project.is_symlink(), "SYMLINK_PATH_HELD")
        state = json.loads(
            read_evidence(contained(project / "state/project-state.json", project))
        )
        env = origin(args.environment)
        require(
            state.get("project_id") == args.project_id
            and state.get("runbook_control", {}).get("status") == "active",
            "ACTIVE_PROJECT_RUNBOOK_REQUIRED",
        )
        require(
            origin(state["runbook_control"].get("server_url")) == env,
            "PROJECT_TARGET_MISMATCH",
        )
        require(args.max_age_seconds > 0, "EXPLICIT_POSITIVE_FRESHNESS_REQUIRED")
        require(
            len(set(args.reader)) == len(args.reader), "LOOKUP_READER_LIST_REQUIRED"
        )
        specs = [
            dict(key=key, method="GET", route=reader_spec(key)[0])
            for key in args.reader
        ]
        output = contained(args.output, project / "artifacts")
        require(not output.exists(), "OUTPUT_ALREADY_EXISTS")
        directory = contained(
            output.with_name(output.stem + "-lookup-capture"), project / "artifacts"
        )
        require(not directory.exists(), "OUTPUT_ALREADY_EXISTS")
        context = (
            json.loads(read_evidence(contained(args.context, project / "artifacts")))
            if args.context
            else {}
        )
        require(
            isinstance(context, dict) and isinstance(context.get("receipts", {}), dict),
            "INVALID_REFERENCE_CONTEXT",
        )
        require(
            not context.get("environment") or origin(context["environment"]) == env,
            "REFERENCE_TARGET_MISMATCH",
        )
        if not args.execute:
            print(
                json.dumps(
                    dict(
                        status="planned",
                        environment=env,
                        readers=specs,
                        written=False,
                        liveCalls=False,
                    )
                )
            )
            return 0
        new_evidence_directory(directory)
        created_directory = True
        bundle = capture_lookup_bundle(
            context, args.reader, env, args.max_age_seconds, core_page_reader(directory, args.properties)
        )
        write_evidence(output, (json.dumps(bundle, ensure_ascii=False, indent=2) + "\n").encode())
        result = dict(
            status="captured", readerKeys=args.reader, output=str(output), written=True
        )
        write_evidence(directory / "capture-result.json", (json.dumps(result, indent=2) + "\n").encode())
        print(json.dumps(result))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as error:
        code = (
            str(error)
            if isinstance(error, ContractError)
            else "INVALID_LOCAL_LOOKUP_INPUT"
        )
        result = dict(
            status="blocked",
            written=False,
            code=code,
            failure_class=(
                "artifact_persistence"
                if isinstance(error, OSError)
                else (
                    error.failure_class
                    if isinstance(error, ReaderError)
                    else "input_validation"
                )
            ),
            nextAction="Inspect the named failure; authentication/transport recovery stays with the core client. No alternate reader or automatic wrapper retry.",
        )
        if isinstance(error, ReaderError):
            result.update(getattr(error, "request_details", {}))
            if error.http_status is not None:
                result["httpStatus"] = error.http_status
            if error.correlation_id is not None:
                result["correlationId"] = error.correlation_id
        if (
            created_directory
            and directory is not None
            and directory.is_dir()
            and not (directory / "capture-result.json").exists()
        ):
            try:
                write_evidence(directory / "capture-result.json", (json.dumps(result, indent=2) + "\n").encode())
            except OSError:
                result["failure_class"] = "artifact_persistence"
                result["diagnosticPersistenceFailed"] = True
        print(json.dumps(result))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
