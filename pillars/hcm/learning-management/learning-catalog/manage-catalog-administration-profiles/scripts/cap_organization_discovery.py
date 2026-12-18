"""CAP-only LOV reads and explicit selection; shared transport, no mutations.

Python 3.11+. Results contain organization reference data: keep raw results in
approved private storage, not tracked/project files. No operating-footprint claim.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sys

import cap_environment
import cap_proposal
import cap_read
import cap_workflow as workflow

PROVIDERS = {
    "country": ("hcmCountriesLov", "TerritoryCode", "CountryName", ("ObsoleteFlag",)),
    "department": ("departmentsLov", "OrganizationId", "Name",
                   ("Status", "SetCode", "EffectiveStartDate", "EffectiveEndDate")),
    "business_unit": ("hcmBusinessUnitsLOV", "BusinessUnitId", "Name", ("Status",)),
    "legal_employer": ("legalEmployersLov", "OrganizationId", "Name",
                       ("LegislationCode", "EffectiveStartDate", "EffectiveEndDate")),
}
BASE = "/hcmRestApi/resources/11.13.18.05/"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    require(isinstance(value, str) and bool(value.strip()) and len(value) <= 1000
            and all(ord(c) >= 32 for c in value), "Invalid reference text")
    return value


def plan_intake(request):
    """Route interpreted business intent offline; no configuration/auth access.

    The agent supplies the understood kind or explicit group labels, with source
    attribution. Reference discovery never invents the customer's operating scope.
    """
    require(isinstance(request, dict) and set(request) <= {"kind", "groups", "source", "offline"},
            "Unsupported organization intake fields")
    source = text(request.get("source"))
    kind, groups = request.get("kind"), request.get("groups", [])
    require(kind is None or kind in PROVIDERS, "Unsupported organization kind")
    require(isinstance(groups, list) and len(groups) <= 100, "Supply at most 100 explicit groups")
    groups = [text(group) for group in groups]
    require(len(set(groups)) == len(groups), "Duplicate group labels require review")
    offline = request.get("offline", False)
    require(type(offline) is bool, "Offline scope must be explicit boolean")
    result = {"source": source, "kind": kind, "write_eligible": False,
              "read_authorized": False, "side_effects": []}
    if groups:
        result.update(status="supplied_groups", route="cap_proposal.draft", groups=groups,
            discovery_required=False,
            next_step="Use supplied groups as business labels; review names, descriptions and visibility. No work-structure matching is required.")
    elif kind is None:
        result.update(status="clarification_required", route=None, discovery_required=False,
            next_step="Which content groups should manage separate catalogs: countries, departments, business units, legal employers, or supplied business groups?")
    else:
        result.update(status="offline_discovery_plan" if offline else "discovery_required",
            route="cap_organization_discovery.discover", discovery_required=True,
            resource=PROVIDERS[kind][0], selection_required=True,
            scope="available_reference_values",
            prerequisites=["selected_project", "confirmed_configured_target", "authorized_shared_read"],
            next_step=("Keep this request offline; provide the intended groups or authorize the declared discovery workflow later."
                       if offline else
                       "Establish project, target and read authorization; retrieve candidate groups through the declared shared read workflow, then ask which groups apply before proposing CAPs."),
            limitations=["Global country choices do not establish customer operating footprint",
                         "Discovery and selection do not authorize CAP creation"])
    return result


def validate(request):
    require(isinstance(request, dict), "Organization request required")
    require(set(request) <= {"kind", "environment", "host", "confirmed_host", "headers", "name"},
            "Unsupported organization request fields")
    require(request.get("kind") in PROVIDERS, "Unsupported organization kind")
    read = {k: v for k, v in request.items() if k not in {"kind", "name"}}
    read["mode"] = "list"
    workflow.validate_read_request(read)
    if "name" in request:
        text(request["name"])
    return read


def readiness(request, project_root):
    read = validate(request)
    nodes = {n["id"]: n for n in workflow.shared_plan()["task"]["nodes"]}
    require(nodes["CAP-SELECT"]["transitions"].get("organization_read") == "CAP-ORG-INPUT"
            and nodes["CAP-ORG-INPUT"]["transitions"].get("passed") == "CAP-ORG-READ"
            and nodes["CAP-ORG-READ"]["transitions"].get("observed") == "CAP-ORG-DONE"
            and nodes["CAP-ORG-DONE"]["action_type"] == "terminal", "Organization read route unavailable")
    workflow.configured_context(read)
    project = Path(project_root).resolve(strict=True)
    require(project.parent == (workflow.REPO / "project").resolve() and project.name != "_template",
            "Select an existing project workspace")
    state_path = project / "state/project-state.json"
    require(state_path.resolve().is_relative_to(project), "Unsafe project state path")
    state = json.loads(state_path.read_text())
    require(isinstance(state, dict), "Invalid project state")
    # Existing binding must agree. No new Run Book or active write readiness needed.
    control = state.get("runbook_control", {})
    require(isinstance(control, dict), "Invalid project binding")
    if control.get("server_url"):
        text(control["server_url"])
        require(cap_environment.same_target(read["environment"], read["host"],
                read["environment"], control["server_url"].rstrip("/")), "Project target mismatch")
    return read


def normalize(row, kind):
    require(isinstance(row, dict), "Malformed reference row")
    _, id_field, name_field, extra = PROVIDERS[kind]
    identifier = row.get(id_field)
    if kind != "country" and type(identifier) is int:
        require(identifier > 0, "Invalid organization identity")
        identifier = str(identifier)
    identifier = text(identifier)
    if kind != "country":
        require(identifier.isascii() and identifier.isdigit() and int(identifier) > 0,
                "Invalid organization identity")
    name = text(row.get(name_field))
    result = {"id": identifier, "name": name, "eligibility": "available_reference"}
    for key in extra:
        value = row.get(key)
        if key == "ObsoleteFlag":
            require(type(value) is bool, "Country obsolete flag unavailable")
            result["eligibility"] = "excluded" if value else "available_reference"
        elif key == "Status":
            require(value in {"A", "I"}, "Organization status unknown")
            result["eligibility"] = "available_reference" if value == "A" else "excluded"
        elif key in {"EffectiveStartDate", "EffectiveEndDate"}:
            require(isinstance(value, str), "Effective date unavailable")
            date.fromisoformat(value)
            result[key] = value
        elif value is not None:
            result[key] = text(value)
    if "EffectiveStartDate" in result:
        require(result["EffectiveStartDate"] <= result["EffectiveEndDate"], "Invalid effective range")
    return result


def discover(request, *, project_root, get=None):
    read = readiness(request, project_root)
    kind = request["kind"]
    resource, key, label, extra = PROVIDERS[kind]
    fields = [key, label, *extra]
    fetch = get or workflow.shared_get
    def page(query, remaining):
        raw = fetch(read, BASE + resource, {**query, "fields": ",".join(fields)}, min(45, remaining))
        if not isinstance(raw, dict) or not isinstance(raw.get("items"), list):
            return raw
        return {**raw, "items": [{"id": item["id"], "record": json.dumps(item)}
                                  for item in (normalize(row, kind) for row in raw["items"])]}
    observed = cap_read.collect_listing(page, {"onlyData": "true", "fields": "id,record"},
                                       identity_fields=("id",), fields=["id", "record"])
    items = [json.loads(row["record"]) for row in observed.pop("items")]
    observed.update(schema_version="1", kind=kind, resource=resource,
        target={"environment": read["environment"], "host": read["host"]},
        observed_at=datetime.now(timezone.utc).isoformat(), scope="available_reference_values",
        items=items, terminal_node="CAP-ORG-DONE", taskCode=workflow.CODE,
        limitations=["Account-visible LOV choices, not customer operating footprint",
                     "Server-default effective date and requested/default language; no historical override",
                     "Pagination is not a transactional snapshot; selected scope is not access or write authorization"])
    if "name" in request:
        observed["name_matches"] = [r["id"] for r in items if r["name"] == request["name"]]
        observed["name_resolution"] = ("incomplete" if not observed["pagination_completed"] else
            "matched" if len(observed["name_matches"]) == 1 else
            "ambiguous" if observed["name_matches"] else "no_accessible_match")
    return observed


def propose_selection(evidence, selected_ids, *, environment, host, source):
    """Explicit user selection, not a fabricated operating-entity assertion."""
    text(source)
    workflow.validate_read_request({"mode": "list", "environment": environment,
                                    "host": host, "confirmed_host": host})
    require(isinstance(evidence, dict) and evidence.get("schema_version") == "1"
            and evidence.get("scope") == "available_reference_values"
            and evidence.get("kind") in PROVIDERS, "Discovery evidence required")
    require(evidence.get("target") == {"environment": environment, "host": host}, "Selection target mismatch")
    require(evidence.get("pagination_completed") is True and not evidence.get("errors"),
            "Complete reference evidence required; do not infer absence from partial results")
    require(isinstance(selected_ids, list) and 0 < len(selected_ids) <= 100
            and all(isinstance(x, str) for x in selected_ids)
            and len(set(selected_ids)) == len(selected_ids), "Select 1..100 distinct reference IDs")
    items = evidence.get("items")
    require(isinstance(items, list) and all(isinstance(r, dict) for r in items), "Invalid reference evidence")
    by_id = {text(r.get("id")): r for r in items}
    require(len(by_id) == len(items), "Duplicate reference identity")
    selected = []
    for identity in selected_ids:
        row = by_id.get(identity)
        require(row is not None and row.get("eligibility") == "available_reference", "Selected reference unavailable/ineligible")
        text(row.get("name"))
        selected.append(row)
    require(len({r["name"] for r in selected}) == len(selected),
            "Selected names collide; review distinct content-group names before proposal")
    result = cap_proposal.draft([{"content_group": r["name"] + " learning",
        "source": source + " / " + evidence["kind"] + ":" + r["id"]} for r in selected])
    result["scope"] = "user_selected_reference_values"
    result["next_step"] = "Review the selected groups, proposed names and visibility; specify ownership and shared content if needed. No contributors or roles are assigned."
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("intake", "discover", "propose"))
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--execute-read", action="store_true")
    args = parser.parse_args()
    try:
        data = json.load(sys.stdin)
        require(not args.execute_read or args.action == "discover", "Read execution applies only to discovery")
        if args.action == "intake":
            result = plan_intake(data)
        elif args.action == "discover":
            require(args.project_root is not None, "Project required")
            if args.execute_read:
                result = discover(data, project_root=args.project_root)
            else:
                readiness(data, args.project_root)
                result = {"status": "ready_for_read", "write_eligible": False}
        else:
            result = propose_selection(data["evidence"], data["selected_ids"], environment=data["environment"],
                                       host=data["host"], source=data["source"])
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if result.get("status") in {"partial", "failed"} else 0
    except (ValueError, OSError, KeyError, TypeError):
        print(json.dumps({"status": "blocked", "write_eligible": False,
                          "next_step": "Review selected kind, target binding, reference contract and shared read access. No write occurred."}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
