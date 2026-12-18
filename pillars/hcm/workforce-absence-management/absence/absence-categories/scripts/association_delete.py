"""Absence Categories association ZAP: offline preview, one-shot execution, readback.

HTTP and OAuth remain owned by core.fusion-api.rest-api-client. This adapter
only selects and validates the Absence-specific dated resource and scope.
"""
from __future__ import annotations

import argparse
import ast
from contextlib import contextmanager
import hashlib
import importlib.util
import json
import os
import re
import stat
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit


REPO = Path(__file__).resolve().parents[6]
CORE_REST_SCRIPTS = REPO / "core/fusion-api/rest-api-client/scripts"
CORE_MODULES = {
    "trusted_http": CORE_REST_SCRIPTS / "trusted_http.py",
    "rest_client_common": CORE_REST_SCRIPTS / "rest_client_common.py",
    "fusion_auth": REPO / "core/auth/fusion-oauth-authentication/scripts/fusion_auth.py",
    "linux_private_storage": REPO / "core/auth/fusion-oauth-authentication/scripts/linux_private_storage.py",
    "windows_private_storage": REPO / "core/auth/fusion-oauth-authentication/scripts/windows_private_storage.py",
}


def core_module(name: str):
    """Load only installation-owned core code; configuration never selects code."""
    expected = CORE_MODULES[name]
    try:
        resolved = expected.resolve(strict=True)
    except OSError as exc:
        raise ImportError("Required core helper is unavailable in this FSCR installation") from exc
    if resolved != expected or not expected.is_file():
        raise ImportError("Core helper is missing or redirected outside the FSCR installation")
    if name == "fusion_auth":
        # Older supported core snapshots keep platform storage in fusion_auth
        # itself. Require companions only when installed or actually imported
        # by that installation; never let a missing companion resolve via cwd.
        auth_tree = ast.parse(expected.read_text(encoding="utf-8"))
        imports = {node.module.split(".")[0] for node in ast.walk(auth_tree)
                   if isinstance(node, ast.ImportFrom) and node.module}
        imports.update(alias.name.split(".")[0] for node in ast.walk(auth_tree)
                       if isinstance(node, ast.Import) for alias in node.names)
        for dependency in ("linux_private_storage", "windows_private_storage"):
            candidate = CORE_MODULES[dependency]
            if (dependency in imports or dependency in sys.modules or
                    candidate.exists() or candidate.is_symlink()):
                core_module(dependency)
    elif name == "rest_client_common":
        core_module("fusion_auth")
    cached = sys.modules.get(name)
    if cached is not None:
        source = getattr(cached, "__file__", None)
        if source is None or Path(source).resolve() != expected:
            raise ImportError("A conflicting core helper is already loaded")
        return cached
    spec = importlib.util.spec_from_file_location(name, expected)
    if spec is None or spec.loader is None:
        raise ImportError("Cannot load the installation-owned core helper")
    module = importlib.util.module_from_spec(spec)
    # Core imports its auth helper by the stable public module name. Bind that
    # dependency first and restore core's temporary path insertion afterwards.
    previous_path = sys.path[:]
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    finally:
        sys.path[:] = previous_path
    return module


_trusted_http = core_module("trusted_http")
https_origin = _trusted_http.https_origin
normalize_service_origin = _trusted_http.normalize_service_origin

RESOURCE = "/hcmRestApi/resources/11.13.18.05/absenceCategories"
PARENT_FIELDS = ("AbsenceCategoryId", "Name", "Status", "LegislationCode",
                 "EffectiveStartDate", "EffectiveEndDate")
CHILD_FIELDS = ("AbsenceTypeCateId", "AbsenceTypeId", "Status",
                "EffectiveStartDate", "EffectiveEndDate")
MAX_AGE_SECONDS = 900


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def identifier(value: object) -> str:
    if isinstance(value, bool) or not re.fullmatch(r"[1-9][0-9]*", str(value)):
        raise ValueError("Expected a positive numeric identifier, not a REST key")
    return str(value)


def iso_date(value: str) -> str:
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("Expected an explicit YYYY-MM-DD date")
    return value


def origin(value: str) -> str:
    https_origin(value)
    parsed = urlsplit(value)
    if parsed.query or parsed.fragment or parsed.path not in ("", "/"):
        raise ValueError("Expected the configured HTTPS service origin")
    return normalize_service_origin(value)


def timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Capture time must include its timezone")
    return parsed.astimezone(timezone.utc)


def recent(snapshot: dict, now: datetime) -> None:
    age = (now - timestamp(snapshot["captured_at"])).total_seconds()
    if not 0 <= age <= MAX_AGE_SECONDS:
        raise ValueError("Capture is stale or in the future; refresh the declared lookups")


def values(row: dict, fields: tuple[str, ...]) -> dict:
    result = {field: row[field] for field in fields}
    for field in fields:
        if field.endswith("Id"):
            result[field] = identifier(result[field])
    start, end = iso_date(result["EffectiveStartDate"]), iso_date(result["EffectiveEndDate"])
    if start > end:
        raise ValueError("Inverted effective range")
    return result


def context_key(row: dict, expected: list[str]) -> str:
    key = row["@context"]["key"]
    if not isinstance(key, str) or key.split(",") != expected:
        raise ValueError("Returned framework-9 key does not match the resolved identity")
    return key


def state(snapshot: dict) -> dict:
    """Validate normalized, complete task-export history; never infer completeness."""
    if snapshot.get("history_complete") is not True or not snapshot.get("history_evidence"):
        raise ValueError("Complete association-history export evidence is required")
    if not snapshot.get("environment"):
        raise ValueError("Environment identity is required")
    origin(snapshot["origin"])
    timestamp(snapshot["captured_at"])
    parent = values(snapshot["parent"], PARENT_FIELDS)
    rows = []
    seen = set()
    for row in snapshot["associations"]:
        item = values(row, CHILD_FIELDS)
        if "AbsenceCategoryId" in row and identifier(row["AbsenceCategoryId"]) != parent["AbsenceCategoryId"]:
            raise ValueError("Association belongs to another category")
        key = context_key(row, [item["AbsenceTypeCateId"], item["EffectiveStartDate"],
                                item["EffectiveEndDate"]])
        if key in seen:
            raise ValueError("Duplicate or ambiguous association slice")
        seen.add(key)
        rows.append(item)
    rows.sort(key=lambda row: (int(row["AbsenceTypeCateId"]), row["EffectiveStartDate"]))
    for previous, current in zip(rows, rows[1:]):
        if previous["AbsenceTypeCateId"] == current["AbsenceTypeCateId"]:
            if (previous["EffectiveEndDate"] >= current["EffectiveStartDate"] or
                    previous["AbsenceTypeId"] != current["AbsenceTypeId"]):
                raise ValueError("Overlapping or inconsistent association history")
    return {"environment": snapshot["environment"], "origin": origin(snapshot["origin"]),
            "parent": parent, "associations": rows}


def prepare(snapshot: dict, key: str, *, operation: str = "zap",
            destructive_intent: bool = False) -> dict:
    if operation != "zap" or destructive_intent is not True:
        raise ValueError("This route requires explicit full-history ZAP intent")
    before = state(snapshot)
    selected = [row for row in snapshot["associations"] if row["@context"]["key"] == key]
    if len(selected) != 1:
        raise ValueError("Select exactly one returned dated association key")
    child = values(selected[0], CHILD_FIELDS)
    parent = before["parent"]
    parent_key = snapshot["parent"]["@context"]["key"]
    parts = parent_key.split(",")
    if len(parts) != 2 or parts[0] != parent["AbsenceCategoryId"]:
        raise ValueError("Expected the returned parent ID,date key")
    lookup_date = iso_date(parts[1])
    if not (parent["EffectiveStartDate"] <= lookup_date <= parent["EffectiveEndDate"] and
            child["EffectiveStartDate"] <= lookup_date <= child["EffectiveEndDate"]):
        raise ValueError("Parent lookup context must cover the selected association slice")
    target_id = child["AbsenceTypeCateId"]
    # This resource rejects effectiveDate on DELETE; keep dated GET context separate.
    request = {"method": "DELETE", "endpoint": f"{RESOURCE}/{parent_key}/child/absenceCategoryTypes/{key}",
               "query": {},
               "headers": {"REST-Framework-Version": "9", "Effective-Of": "RangeMode=ZAP"},
               "body": None}
    plan = {"schema_version": 2, "operation": "association-zap", "before": before,
            "snapshot": snapshot, "association_key": key, "request": request,
            "lookup_query": {"effectiveDate": lookup_date},
            "target_id": target_id,
            "removed_slices": [row for row in before["associations"] if row["AbsenceTypeCateId"] == target_id]}
    return {**plan, "sha256": digest(plan)}


def verify_plan(plan: dict) -> None:
    rebuilt = prepare(plan["snapshot"], plan["association_key"], destructive_intent=True)
    if rebuilt != plan:
        raise ValueError("Preview changed or is malformed; prepare and approve a new preview")


def directory_handles_available() -> bool:
    return hasattr(os, "O_NOFOLLOW") and os.open in os.supports_dir_fd


def unredirected(path: Path) -> None:
    """Reject symlinks and Windows junction/reparse components, including parents."""
    for component in (*reversed(path.parents), path):
        try:
            info = component.lstat()
        except FileNotFoundError:
            continue
        if (stat.S_ISLNK(info.st_mode) or
                getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)):
            raise ValueError("Artifact paths must not use symlinks or reparse points")
    if path.resolve() != path:
        raise ValueError("Artifact path changed its canonical destination")


def regular_file(info) -> None:
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("Artifact must be a regular, single-link file")


@contextmanager
def artifact_directory(path: Path, *, create: bool = False):
    """Use directory handles where supported; otherwise guard portable file IO.

    The Windows/portable branch checks canonical paths and reparse points before
    each operation. It does not promise protection from concurrent hostile
    filesystem changes; run it only in the user's controlled project workspace.
    """
    path = path.absolute()
    project_root = REPO / "project"
    if path.is_relative_to(project_root):
        path = project_file(str(path))
    else:
        # Library callers supply their artifact root; CLI callers are always
        # bound to project_file. Preserve canonical OS temporary directories.
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError("Artifact paths must not use symlinks")
        path = path.parent.resolve() / path.name
    if not directory_handles_available():
        unredirected(path)
        if create:
            for component in (*reversed(path.parent.parents), path.parent):
                unredirected(component)
                component.mkdir(mode=0o700, exist_ok=True)
                unredirected(component)
        unredirected(path.parent)
        if not path.parent.is_dir():
            raise ValueError("Artifact parent must be an existing directory")
        yield path.parent, path.name
        return
    descriptor = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for component in path.parent.parts[1:]:
            if create:
                try:
                    os.mkdir(component, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        yield descriptor, path.name
    finally:
        os.close(descriptor)


def _write_new(directory: int | Path, name: str, data: dict) -> None:
    if isinstance(directory, Path):
        target = directory / name
        unredirected(target)
        descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    else:
        descriptor = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=directory)
    with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def save_new(path: Path, data: dict) -> None:
    with artifact_directory(path, create=True) as (directory, name):
        _write_new(directory, name, data)


def update_result(path: Path, data: dict) -> None:
    with artifact_directory(path) as (directory, name):
        if isinstance(directory, Path):
            target, temporary = directory / name, directory / (name + ".next")
            unredirected(target)
            before = target.lstat()
            regular_file(before)
            _write_new(directory, temporary.name, data)
            unredirected(target)
            unredirected(temporary)
            current = target.lstat()
            regular_file(current)
            regular_file(temporary.lstat())
            if (before.st_dev, before.st_ino) != (current.st_dev, current.st_ino):
                raise ValueError("Execution journal changed during persistence")
            os.replace(temporary, target)
            return
        before = os.stat(name, dir_fd=directory, follow_symlinks=False)
        regular_file(before)
        temporary = name + ".next"
        _write_new(directory, temporary, data)
        current = os.stat(name, dir_fd=directory, follow_symlinks=False)
        if (before.st_dev, before.st_ino) != (current.st_dev, current.st_ino):
            raise ValueError("Execution journal changed during persistence")
        os.replace(temporary, name, src_dir_fd=directory, dst_dir_fd=directory)
        os.fsync(directory)


def execute(plan: dict, fresh: dict, approved_sha256: str, approval_ref: str,
            result_path: Path, client, *, now: datetime | None = None) -> dict:
    """No write retry, including 401/403 or lost acknowledgement. Existing journal blocks replay."""
    verify_plan(plan)
    if approved_sha256 != plan["sha256"] or not approval_ref.strip():
        raise ValueError("Exact preview hash and explicit approval reference are required")
    now = now or datetime.now(timezone.utc)
    recent(fresh, now)
    if state(fresh) != plan["before"]:
        raise ValueError("Category or association history drifted; prepare a new preview")
    if client.environment != plan["before"]["environment"] or client.origin != plan["before"]["origin"]:
        raise ValueError("Configured environment differs from the approved target")
    record = {"status": "preflight", "stage": "identity_readback", "sha256": plan["sha256"],
              "environment": client.environment, "operation": plan["operation"],
              "approval_ref": approval_ref, "started_at": now.isoformat(), "errors": []}
    save_new(result_path, record)
    attempted = False
    try:
        request = plan["request"]
        parent_status, parent, _ = client.call("GET", request["endpoint"].split("/child/")[0],
                                   plan["lookup_query"], {"REST-Framework-Version": "9"})
        if parent_status != 200 or values(parent, PARENT_FIELDS) != plan["before"]["parent"]:
            raise ValueError("Parent changed after approval")
        status, child, _ = client.call("GET", request["endpoint"], plan["lookup_query"],
                                      {"REST-Framework-Version": "9"})
        expected = next(row for row in plan["removed_slices"]
                        if row["EffectiveStartDate"] == plan["association_key"].split(",")[1])
        if status != 200 or values(child, CHILD_FIELDS) != expected:
            raise ValueError("Selected association changed after approval")
        context_key(child, plan["association_key"].split(","))
        record.update(status="pending", stage="delete")
        update_result(result_path, record)
        attempted = True
        status, _, _ = client.call("DELETE", request["endpoint"], request["query"], request["headers"])
        if not 200 <= status < 300:
            raise RuntimeError("DELETE returned an unsuccessful HTTP status")
        record.update(status="submitted_requires_readback", stage="history_readback", http_status=status)
    except Exception as exc:
        code = getattr(exc, "status_code", None)
        failure = ("auth/authz" if code in (401, 403) else "Fusion API" if code else
                   "artifact persistence" if isinstance(exc, OSError) and not isinstance(exc, TimeoutError) else
                   "input validation" if isinstance(exc, (ValueError, KeyError, TypeError)) else
                   "transport/environment")
        record.update(status="uncertain" if attempted else "failed")
        record["errors"].append({"failure_class": failure, "http_status": code,
                                 "oracle_error_codes": sorted(set(re.findall(
                                     r"\b(?:ANC|JBO|FND|HRC|PER|ORA)-[A-Z0-9]+\b", getattr(exc, "body", "")))),
                                 "message": "Execution stopped; reconcile current state before any new approval.",
                                 "recommended_action": "Run declared read-only history verification; do not replay."})
    record["finished_at"] = datetime.now(timezone.utc).isoformat()
    update_result(result_path, record)
    return record


def validate_readback(plan: dict, after: dict) -> dict:
    verify_plan(plan)
    observed = state(after)
    before = plan["before"]
    errors = []
    for field in ("environment", "origin", "parent"):
        if before[field] != observed[field]:
            errors.append(f"{field} changed")
    if any(row["AbsenceTypeCateId"] == plan["target_id"] for row in observed["associations"]):
        errors.append("Target association still has effective-dated records")
    siblings = [row for row in before["associations"] if row["AbsenceTypeCateId"] != plan["target_id"]]
    remaining = [row for row in observed["associations"] if row["AbsenceTypeCateId"] != plan["target_id"]]
    if remaining != siblings:
        errors.append("Other association history changed")
    return {"status": "verified" if not errors else "failed", "sha256": plan["sha256"],
            "stage": "history_readback", "errors": errors}


class CoreClient:
    def __init__(self, properties: Path):
        core = core_module("rest_client_common")
        self.core = core
        self.props = core.read_properties(properties)
        core.require_props(self.props, ["environment", "restBaseUrl"])
        self.environment = self.props["environment"]
        self.origin = origin(self.props["restBaseUrl"])
        self._profile_binding = self.profile_binding()
        self.token = None

    def profile_binding(self):
        return (self.props["environment"], origin(self.props["restBaseUrl"]), digest(self.props))

    def call(self, method, endpoint, query, headers):
        binding = self.profile_binding()
        # The constructor pins the complete selected profile, including client,
        # issuer and scope. A cached token is never reused after profile drift.
        if not hasattr(self, "_profile_binding"):
            self._profile_binding = binding
        if (binding != self._profile_binding or
                getattr(self, "environment", binding[0]) != binding[0] or
                getattr(self, "origin", binding[1]) != binding[1]):
            raise ValueError("Configured environment/profile changed; start a new approved invocation")
        # This adapter's only write is the dated association ZAP. Validate the
        # complete route before authentication; a category prefix is insufficient.
        dated_id = r"[1-9][0-9]*,([0-9]{4}-[0-9]{2}-[0-9]{2})"
        parent_route = re.escape(RESOURCE) + "/" + dated_id
        child_route = parent_route + r"/child/absenceCategoryTypes/" + dated_id + r",([0-9]{4}-[0-9]{2}-[0-9]{2})"
        route = re.fullmatch(child_route, endpoint) if isinstance(endpoint, str) else None
        parent_route_match = (re.fullmatch(parent_route, endpoint)
                              if isinstance(endpoint, str) and method == "GET" else None)
        if method not in {"GET", "DELETE"} or not (route or parent_route_match):
            raise ValueError("Only the declared category identity reads and association DELETE are supported")
        for value in (route or parent_route_match).groups():
            iso_date(value)
        if route and not route[2] <= route[1] <= route[3]:
            raise ValueError("Category lookup date must cover the selected association slice")
        if method == "DELETE":
            if query or headers != {"REST-Framework-Version": "9", "Effective-Of": "RangeMode=ZAP"}:
                raise ValueError("Association DELETE requires its exact ZAP headers and no query parameters")
        elif (query != {"effectiveDate": (route or parent_route_match)[1]}
              or headers != {"REST-Framework-Version": "9"}):
            raise ValueError("Identity reads require the selected date and framework-9 headers")
        url = self.core.build_url(self.props, endpoint, query)
        if self.token is None:
            self.token = self.core.get_access_token(self.props, token_cache="auto")
        content, response_headers, status = self.core.request_bytes(
            self.props, url, method=method, access_token=self.token, headers=headers,
            json_body=None, timeout=60)
        return status, json.loads(content) if content and method == "GET" else None, response_headers


def project_file(raw: str) -> Path:
    path = Path(raw).absolute()
    root = REPO / "project"
    relative = path.relative_to(root)
    if (len(relative.parts) < 3 or relative.parts[0] in {"_template", ".", ".."}
            or any(part in {".", ".."} for part in relative.parts)
            or relative.parts[1] not in {"artifacts", "exports", "baselines", "decisions", "blueprints", "state"}):
        raise ValueError("Runtime artifacts must be inside the selected project workspace")
    unredirected(path)
    return path


def load(raw: str) -> dict:
    with artifact_directory(project_file(raw)) as (directory, name):
        if isinstance(directory, Path):
            target = directory / name
            unredirected(target)
            before = target.lstat()
            regular_file(before)
            with target.open("r", encoding="utf-8") as stream:
                current = os.fstat(stream.fileno())
                regular_file(current)
                unredirected(target)
                if (before.st_dev, before.st_ino) != (current.st_dev, current.st_ino):
                    raise ValueError("Input artifact changed during read")
                return json.load(stream)
        descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(descriptor, "r", encoding="utf-8") as stream:
            info = os.fstat(stream.fileno())
            regular_file(info)
            return json.load(stream)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    preview = sub.add_parser("prepare", help="Offline preview; performs no external requests")
    preview.add_argument("--snapshot", required=True)
    preview.add_argument("--association-key", required=True)
    preview.add_argument("--destructive-intent", action="store_true")
    preview.add_argument("--output", required=True)
    live = sub.add_parser("execute", help="One approved association ZAP; never retries")
    live.add_argument("--plan", required=True)
    live.add_argument("--fresh-snapshot", required=True)
    live.add_argument("--approved-sha256", required=True)
    live.add_argument("--approval-ref", required=True)
    live.add_argument("--properties", type=Path, default=REPO / "core/auth/fusionEnv.properties")
    live.add_argument("--output", required=True)
    check = sub.add_parser("validate-readback", help="Offline complete-history comparison")
    check.add_argument("--plan", required=True)
    check.add_argument("--after", required=True)
    check.add_argument("--execution-result", required=True)
    check.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        output = project_file(args.output)
        selected_project = output.relative_to(REPO / "project").parts[0]
        for field in ("snapshot", "plan", "fresh_snapshot", "after", "execution_result"):
            raw = getattr(args, field, None)
            if raw is not None and project_file(raw).relative_to(REPO / "project").parts[0] != selected_project:
                raise ValueError("Every input and output must belong to the same selected project")
        if args.command == "prepare":
            result = prepare(load(args.snapshot), args.association_key, destructive_intent=args.destructive_intent)
            save_new(output, result)
        elif args.command == "execute":
            result = execute(load(args.plan), load(args.fresh_snapshot), args.approved_sha256,
                             args.approval_ref, output, CoreClient(args.properties))
        else:
            plan, after, execution = load(args.plan), load(args.after), load(args.execution_result)
            if (execution["sha256"] != plan["sha256"] or
                    execution["status"] not in ("submitted_requires_readback", "uncertain", "pending") or
                    timestamp(after["captured_at"]) <= timestamp(execution.get("finished_at", execution["started_at"]))):
                raise ValueError("Readback must follow this exact execution attempt")
            result = validate_readback(plan, after)
            save_new(output, result)
        print(json.dumps({"status": result.get("status", "prepared"), "output": str(output)}))
        return 0 if result.get("status", "prepared") in ("prepared", "verified", "submitted_requires_readback") else 1
    except (ValueError, KeyError, TypeError, OSError, ImportError) as exc:
        # No arbitrary server errors, URLs, tokens or response bodies reach stdout.
        diagnostic = {"status": "failed", "stage": args.command,
                      "failure_class": "artifact persistence" if isinstance(exc, OSError) else "input validation",
                      "message": str(exc) if isinstance(exc, ValueError) else "Invalid input or artifact persistence failure"}
        if "output" in locals() and not output.exists():
            try:
                save_new(output, diagnostic)
            except OSError:
                pass  # The nonzero exit and stdout diagnostic remain available to the runner.
        print(json.dumps(diagnostic))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
