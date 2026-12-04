"""Local approval binding and receipt bookkeeping for the governed provider.

This module never authenticates, sends HTTP, launches a client, or infers human
approval. The assisted Apps Common Profile Options workflow owns execution.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[6]
TASK_CODE = "PJC_DEF_EXPENDITURE_ITEM_DATE_FOR_SUPPLIER_CST_PROFILE_OPT"
COLLECTION = "/fscmRestApi/resources/11.13.18.05/profileOptions/PJC_DEFAULT_EI_DATE/child/siteProfileOptionValues"
METHODS = ["POST","PATCH"]
VALUES = ["POTRNSDT","INVGLDT","INVSYSDT","INVTRNSDT"]
PROVIDER = "core.fusion-api.apps-common.profile-options"


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate JSON property")
            result[key] = value
        return result
    def invalid(_):
        raise ValueError("Non-finite or fractional JSON number")
    result = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                        parse_constant=invalid, parse_float=invalid)
    if not isinstance(result, dict) or not result:
        raise ValueError("Expected a nonempty JSON object")
    return result


def wire_bytes(value):
    return json.dumps(value, allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def private_open(path, mode, encoding=None):
    return os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600),
                     mode, encoding=encoding)


def save_attempt(path, value, *, new=False):
    temporary = None
    try:
        if new:
            with private_open(path, "wb") as stream:
                stream.write(wire_bytes(value))
                stream.flush()
                os.fsync(stream.fileno())
        else:
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".receipt-",
                                             delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(wire_bytes(value))
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
        descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def prepare_body(source, output):
    destination = Path(output).resolve()
    if destination.is_relative_to(ROOT):
        raise ValueError("Raw payload belongs in private runtime scratch outside the repository")
    raw = wire_bytes(strict_json(Path(source).read_bytes()))
    with private_open(destination, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return digest(raw)


def target(properties_file):
    selected = {}
    for raw in Path(properties_file).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator:
            raise ValueError("Invalid properties syntax")
        if key.strip() in {"environment", "restBaseUrl"}:
            if key.strip() in selected or not value.strip():
                raise ValueError("Duplicate or empty target identity")
            selected[key.strip()] = value.strip()
    if set(selected) != {"environment", "restBaseUrl"}:
        raise ValueError("Explicit configured target required")
    origin = urlsplit(selected["restBaseUrl"])
    if (origin.scheme != "https" or not origin.hostname or origin.username or origin.password
            or origin.path not in {"", "/"} or origin.query or origin.fragment):
        raise ValueError("Configured target must be an HTTPS origin")
    origin.port  # Reject malformed/out-of-range ports before a handoff.
    return selected


def validate_endpoint(method, endpoint):
    expected = COLLECTION if method == "POST" else COLLECTION + "/SITE"
    if method not in METHODS or endpoint != expected:
        raise ValueError("Unsupported task operation or endpoint")


def validate_body(method, body):
    expected = {"ProfileOptionValue"} | ({"LevelValue"} if method == "POST" else set())
    if (set(body) != expected or body["ProfileOptionValue"] not in VALUES
            or ("LevelValue" in body and body["LevelValue"] != "SITE")):
        raise ValueError("Payload exceeds the fixed task domain")


def attempt_path(path):
    candidate = Path(path).resolve()
    projects = (ROOT / "project").resolve()
    if not candidate.is_relative_to(projects):
        raise ValueError("Receipt belongs in the selected project")
    relative = candidate.relative_to(projects)
    if (len(relative.parts) < 3 or relative.parts[0] == "_template"
            or relative.parts[1] != "artifacts"):
        raise ValueError("Receipt belongs in non-template project artifacts")
    artifacts = (projects / relative.parts[0] / "artifacts").resolve()
    if not candidate.is_relative_to(artifacts) or not candidate.parent.is_dir():
        raise ValueError("Existing contained artifact directory required")
    return candidate


def reserve(approval, *, body_file, properties_file, output, attempt_file):
    """Freeze a provider handoff once; no external operation is performed."""
    approval = dict(approval)
    body_path, props_path, out = [Path(p).resolve() for p in
                                 (body_file, properties_file, output)]
    attempt = attempt_path(attempt_file)
    if len({body_path, props_path, out, attempt}) != 4:
        raise ValueError("Inputs and outputs must be distinct")
    if any(p.is_relative_to(ROOT) for p in (body_path, out)):
        raise ValueError("Raw handoff and body belong in private external scratch")
    if not out.parent.is_dir() or out.exists() or attempt.exists():
        raise ValueError("Existing handoff or consumed attempt requires reconciliation")
    method, endpoint = approval.get("method"), approval.get("endpoint")
    validate_endpoint(method, endpoint)
    if (approval.get("approved") is not True or approval.get("task_code") != TASK_CODE
            or approval.get("attempt_file") != str(attempt)
            or not isinstance(approval.get("approval_reference"), str)
            or not approval["approval_reference"].strip()):
        raise ValueError("Explicit task-bound workflow approval required")
    selected = target(props_path)
    if (approval.get("environment") != selected["environment"]
            or approval.get("rest_base_url") != selected["restBaseUrl"]):
        raise ValueError("Approval belongs to another configured target")
    raw = body_path.read_bytes()
    if digest(raw) != approval.get("payload_sha256"):
        raise ValueError("Approved payload changed")
    body = strict_json(raw)
    if wire_bytes(body) != raw:
        raise ValueError("Prepare canonical bytes before approval")
    validate_body(method, body)
    language, etag = approval.get("language"), approval.get("if_match")
    if language is not None and (not isinstance(language, str) or len(language) > 63
            or not re.fullmatch(r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*", language)
            or language.lower() in {"und", "mul", "mis", "zxx"}):
        raise ValueError("Invalid approved language")
    if etag is not None and (not isinstance(etag, str) or not etag.strip()
            or etag.strip() == "*" or "\r" in etag or "\n" in etag):
        raise ValueError("Invalid approved conditional validator")
    binding = {key: approval[key] for key in
               ("task_code", "environment", "rest_base_url", "approval_reference",
                "method", "endpoint", "payload_sha256")}
    binding.update(provider=PROVIDER, language=language, if_match=etag)
    action_hash = digest(wire_bytes(binding))
    # Conditional validators stay only in private runtime handoff/receipt files.
    # Durable project evidence retains the binding digest, never the raw ETag.
    record = {key: value for key, value in binding.items() if key != "if_match"}
    record.update(if_match_sha256=digest(wire_bytes(etag)),
                  action_sha256=action_hash, status="handoff_reserved", verified=False)
    # Filename-independent consumed approval marker inside this selected project.
    selected_project = attempt.relative_to((ROOT / "project").resolve()).parts[0]
    artifacts = ((ROOT / "project").resolve() / selected_project / "artifacts").resolve()
    guard = artifacts / ("consumed-" + digest(wire_bytes(
        [TASK_CODE, selected, approval["approval_reference"]])) + ".json")
    if guard in {body_path, props_path, out, attempt}:
        raise ValueError("Approval marker conflicts with another path")
    save_attempt(guard, record, new=True)
    save_attempt(attempt, record, new=True)
    handoff = dict(record, if_match=etag, attempt_file=str(attempt), body_file=str(body_path),
                   properties_file=str(props_path), network_call_made=False)
    with private_open(out, "wb") as stream:
        stream.write(wire_bytes(handoff))
        stream.flush()
        os.fsync(stream.fileno())
    return handoff


def record_result(handoff_file, provider_receipt_file):
    """Record task-owned normalization of observed provider evidence, not execute."""
    handoff = strict_json(Path(handoff_file).read_bytes())
    attempt = attempt_path(handoff["attempt_file"])
    record = strict_json(attempt.read_bytes())
    receipt = strict_json(Path(provider_receipt_file).read_bytes())
    keys = ("provider", "task_code", "environment", "rest_base_url", "approval_reference",
            "method", "endpoint", "payload_sha256", "action_sha256", "language")
    if any(handoff.get(k) != record.get(k) or receipt.get(k) != record.get(k) for k in keys):
        raise ValueError("Provider evidence belongs to a different approved action")
    if (digest(wire_bytes(handoff.get("if_match"))) != record.get("if_match_sha256")
            or receipt.get("if_match") != handoff.get("if_match")):
        raise ValueError("Conditional validator differs from the approved binding")
    validate_endpoint(record["method"], record["endpoint"])
    if record["provider"] != PROVIDER or record["task_code"] != TASK_CODE:
        raise ValueError("Wrong provider or task")
    if target(handoff["properties_file"]) != {
            "environment": record["environment"], "restBaseUrl": record["rest_base_url"]}:
        raise ValueError("Configured target changed; reconcile")
    if digest(Path(handoff["body_file"]).read_bytes()) != record["payload_sha256"]:
        raise ValueError("Payload changed; reconcile")
    status = receipt.get("http_status")
    if type(status) is not int or not 100 <= status <= 599:
        raise ValueError("Observed HTTP status required; never infer acceptance")
    evidence = Path(receipt["evidence_file"]).resolve()
    if (evidence.is_relative_to(ROOT) or not evidence.is_file()
            or digest(evidence.read_bytes()) != receipt.get("evidence_sha256")):
        raise ValueError("Private provider evidence does not match")
    evidence_hash = digest(wire_bytes(receipt))
    if record["status"] != "handoff_reserved":
        if record.get("provider_receipt_sha256") == evidence_hash:
            return record
        raise ValueError("Attempt already recorded; reconcile without replay")
    expected = 201 if record["method"] == "POST" else 200
    record.update(status="accepted" if status == expected else "rejected_or_unexpected",
                  http_status=status, provider_receipt_sha256=evidence_hash, verified=False)
    save_attempt(attempt, record)
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prepare = sub.add_parser("prepare", help="Prepare local bytes before approval")
    prepare.add_argument("--source", required=True)
    prepare.add_argument("--output", required=True)
    reserve_parser = sub.add_parser("reserve", help="Reserve approved provider handoff; no network")
    for name in ("approval-file", "body-file", "properties", "output", "attempt-file"):
        reserve_parser.add_argument("--" + name, required=True)
    record_parser = sub.add_parser("record", help="Record observed provider result; no network")
    record_parser.add_argument("--handoff-file", required=True)
    record_parser.add_argument("--provider-receipt-file", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            print(prepare_body(args.source, args.output))
        elif args.command == "reserve":
            reserve(strict_json(Path(args.approval_file).read_bytes()),
                    body_file=args.body_file, properties_file=args.properties,
                    output=args.output, attempt_file=args.attempt_file)
            print("Handoff reserved; invoke the governed provider once under the active workflow")
        else:
            result = record_result(args.handoff_file, args.provider_receipt_file)
            print(result["status"] + "; independent saved-value verification is still required")
        return 0
    except Exception as error:
        failure_class = "artifact_persistence" if isinstance(error, OSError) else "input_validation"
        print(json.dumps({"status": "failed", "stage": args.command,
                          "failure_class": failure_class, "network_call_made": False,
                          "next_action": "Retain evidence; reconcile consumed attempts without replay"}),
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
