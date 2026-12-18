"""Prepare private, additive UserRole source for the existing Common workflow.

No ZIP/import/approval/HTTP/login/ESS operation. The Common skill owns validation,
immutable ZIP staging, core Data Loader approval, submission and LDAP follow-up.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import cap_platform as platform_support
from pathlib import Path
import stat
import sys

from cap_paths import repository_root
import cap_security_plan as security

REPO = repository_root(Path(__file__).resolve().parents[1])
USER_HEADER = ["PersonNumber"]
ROLE_HEADER = ["PersonNumber", "RoleCommonName", "AddRemoveRole"]
SCHEMA = "cap-security-handoff-v1"
MAX_SOURCE = 1024 * 1024
COMMON_MANIFEST = REPO / "pillars/common/security-console/bulk-user-role-provisioning/SKILL.md"


def route():
    """Check the compiled conditional branch; no live readiness is implied."""
    import cap_workflow
    plan = cap_workflow.shared_plan()
    security.require(plan.get("validation", {}).get("status") == "ready", "CAP security plan is not compiled/ready")
    nodes = {node["id"]: node for node in plan["task"]["nodes"]}
    security.require(nodes["CAP-SELECT"]["transitions"].get("security_handoff") == "CAP-SECH-INPUT"
                     and nodes["CAP-SECH-INPUT"]["transitions"].get("passed") == "CAP-SECH-PREPARE"
                     and nodes["CAP-SECH-PREPARE"]["transitions"].get("passed") == "CAP-SECH-DONE"
                     and nodes["CAP-SECH-DONE"]["action_type"] == "terminal",
                     "Declared CAP security handoff route is unavailable")
    content = COMMON_MANIFEST.read_bytes()
    security.require(('skill_id: "' + security.COMMON_SKILL + '"').encode() in content,
                     "Common security provisioning manifest is unavailable")
    return hashlib.sha256(content).hexdigest()


def private_path(value, *, directory=False):
    path = Path(value).absolute()
    security.require(not any(p.is_symlink() for p in (path, *path.parents))
                     and path == path.resolve(), "Private paths must be canonical and must not use symlinks")
    security.require(not path.is_relative_to(REPO), "Security artifacts must remain outside the repository/project")
    parent = path if directory else path.parent
    info = parent.stat()
    security.require(stat.S_ISDIR(info.st_mode) and platform_support.owned(parent, private=True), "Private directory must be owner-only")
    return path


def read_private(value):
    path = private_path(value)
    fd = platform_support.open_file(path, os.O_RDONLY, private=True)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        security.require(stat.S_ISREG(info.st_mode) and platform_support.owned(path, private=True, info=info) and info.st_size <= MAX_SOURCE,
                         "Private file must be owner-only, regular and bounded")
        return stream.read(MAX_SOURCE + 1)


def save_new(path, data):
    fd = platform_support.open_file(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, private=True)
    owned = os.fstat(fd)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    except BaseException:
        # Remove only the file this exclusive create owns, not a pre-existing or
        # concurrently replaced artifact. Never retain a partial private source.
        current = path.lstat()
        if (current.st_dev, current.st_ino) == (owned.st_dev, owned.st_ino):
            path.unlink()
        raise


def cell(value):
    security.require(isinstance(value, str) and 1 <= len(value) <= 200
                     and value == value.strip() and not any(ord(c) < 32 or c in "|\\" for c in value)
                     and value not in {"#NULL", "#RETAIN", "#ESCAPE"}, "Exact safe HDL identity required")
    return value


def identity_digest(username, person_number):
    return security.digest({"username": username, "person_number": person_number})


def source(request, identities, contract, *, now=None):
    """Build additive DAT bytes in memory; all private inputs remain transient.

    The canonical headers come from Oracle's User-update examples. Current
    target metadata must corroborate them; no account lifecycle fields allowed.
    """
    now = security.clock(now)
    plan = security.assess(request, now=now)
    security.require(plan["status"] == "ready_for_handoff", "A complete missing-assignment plan is required")
    security.shape(contract, {"target", "source_ref", "observed_at", "verified", "user_header", "role_header",
                              "file_name", "operation", "assignment_action"})
    security.require(security.attributed(contract, plan["target"], now, request.get("max_age_seconds", 3600))
                     and contract["verified"] is True and contract["user_header"] == USER_HEADER
                     and contract["role_header"] == ROLE_HEADER and contract["file_name"] == "User.dat"
                     and contract["operation"] == "MERGE" and contract["assignment_action"] == "ADD",
                     "Current target UserRole additive contract required")
    security.require(isinstance(identities, list) and len(identities) == len(plan["assignments"]),
                     "Exactly the missing account mappings are required")
    expected = {row["account_ref"]: row for row in request["accounts"]}
    aliases = {row["account_ref"] for row in plan["assignments"]}
    resolved, people, usernames = {}, set(), set()
    for entry in identities:
        security.shape(entry, {"target", "account_ref", "source_ref", "observed_at", "identity_verified",
                               "status", "username", "person_number"})
        alias = security.reference(entry["account_ref"])
        security.require(alias in aliases and alias not in resolved, "Unexpected or repeated account mapping")
        security.require(security.attributed(entry, plan["target"], now, request.get("max_age_seconds", 3600), alias)
                         and entry["identity_verified"] is True and entry["status"] == "resolved_active",
                         "Fresh exact active account mapping required")
        username, number = cell(entry["username"]), cell(entry["person_number"])
        security.require(identity_digest(username, number) == expected[alias]["identity"]["identity_sha256"],
                         "Private mapping differs from assessed identity")
        security.require(number not in people and username not in usernames,
                         "Alias duplicates must be reconciled before preparation")
        people.add(number)
        usernames.add(username)
        resolved[alias] = number
    lines = ["METADATA|User|PersonNumber"]
    lines.extend("MERGE|User|" + resolved[row["account_ref"]] for row in plan["assignments"])
    lines.append("METADATA|UserRole|PersonNumber|RoleCommonName|AddRemoveRole")
    lines.extend("MERGE|UserRole|" + resolved[row["account_ref"]] + "|" + row["role_code"] + "|ADD"
                 for row in plan["assignments"])
    return ("\n".join(lines) + "\n").encode("utf-8"), plan


def prepare(request, identities, contract, *, project_id, private_output, now=None):
    """Persist only in an existing private directory; return a sanitized receipt.

    Handoff is not submission. Project binding, runbook, privileges, conversion
    validation and exact immutable import approval remain Common/core gates.
    """
    security.reference(project_id)
    data, plan = source(request, identities, contract, now=now)
    common_digest = route()
    output = private_path(private_output, directory=True)
    dat, envelope_path = output / "User.dat", output / "cap-security-handoff.json"
    security.require(not dat.exists() and not envelope_path.exists(), "Private handoff files already exist")
    checksum = hashlib.sha256(data).hexdigest()
    envelope = {"schema": SCHEMA, "skill_id": security.COMMON_SKILL, "plan": plan,
                "source_sha256": checksum, "assignment_count": len(plan["assignments"]),
                "common_manifest_sha256": common_digest,
                "request": request, "identities": identities, "contract": contract,
                "common_inputs": {"project_id": project_id, "target_environment": plan["target"],
                    "user_role_source": str(dat), "data_set_name": "CAP_SECURITY_" + checksum[:16],
                    "file_action": "IMPORT_AND_LOAD", "execution_approval": None},
                "write_eligible": False}
    encoded = (json.dumps(envelope, indent=2, allow_nan=False) + "\n").encode()
    security.require(len(encoded) <= MAX_SOURCE, "Private handoff exceeds the bounded source size")
    save_new(dat, data)
    try:
        save_new(envelope_path, encoded)
    except (OSError, ValueError, TypeError):
        dat.unlink()
        raise
    return {"status": "handoff_prepared", "handoff_skill": security.COMMON_SKILL,
            "target": plan["target"], "proposal_id": plan["proposal_id"], "revision": plan["revision"],
            "request_sha256": plan["request_sha256"], "source_sha256": checksum,
            "assignment_count": len(plan["assignments"]), "private_handoff_saved": True,
            "write_eligible": False, "approval_required": True,
            "next_step": "Validate the private source through Common Bulk User Role Provisioning, then obtain its exact import approval."}


def validate_retained(path, *, current_request, project_id, now=None):
    """Reassess freshness and bind unchanged private source before Common handoff.

    Returns private Common inputs to the caller, never grants or runs anything.
    An altered target/account/role/revision requires a new source and approval.
    """
    path = private_path(path)
    envelope = json.loads(read_private(path))
    security.require(envelope.get("common_manifest_sha256") == route(), "Common provisioning contract changed; reassess the handoff")
    security.require(envelope.get("schema") == SCHEMA and envelope.get("skill_id") == security.COMMON_SKILL,
                     "Declared security handoff required")
    security.require(security.digest(current_request) == envelope["plan"]["request_sha256"]
                     and envelope["request"] == current_request, "Security request changed; prepare a new handoff")
    data, current = source(current_request, envelope["identities"], envelope["contract"], now=now)
    inputs = envelope["common_inputs"]
    security.shape(inputs, {"project_id", "target_environment", "user_role_source", "data_set_name",
                            "file_action", "execution_approval"})
    security.require(inputs.get("project_id") == security.reference(project_id)
                     and inputs.get("target_environment") == current["target"]
                     and inputs.get("execution_approval") is None and inputs.get("file_action") == "IMPORT_AND_LOAD",
                     "Security handoff project/target/approval mismatch")
    expected_source = path.parent / "User.dat"
    checksum = hashlib.sha256(data).hexdigest()
    security.require(inputs.get("user_role_source") == str(expected_source)
                     and read_private(expected_source) == data and envelope.get("source_sha256") == checksum
                     and inputs.get("data_set_name") == "CAP_SECURITY_" + checksum[:16]
                     and envelope.get("assignment_count") == len(current["assignments"]),
                     "Security artifact changed; no approval or submission reuse")
    security.require(envelope["plan"]["accounts"] == current["accounts"]
                     and envelope["plan"]["assignments"] == current["assignments"], "Security plan integrity mismatch")
    return dict(inputs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request-stdin", required=True, action="store_true")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--private-output", required=True)
    args = parser.parse_args()
    try:
        value = json.load(sys.stdin)
        security.shape(value, {"request", "identities", "contract"})
        result = prepare(**value, project_id=args.project_id, private_output=args.private_output)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        print(json.dumps({"status": "handoff_blocked", "write_eligible": False,
                          "failure_class": "artifact_persistence" if isinstance(error, OSError) else "input_validation",
                          "next_step": "Resolve security evidence, private-path or source-contract blockers; no import occurred."}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
