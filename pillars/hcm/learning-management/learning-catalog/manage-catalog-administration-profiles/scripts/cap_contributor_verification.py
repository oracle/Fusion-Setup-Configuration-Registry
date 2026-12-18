"""Bounded shared-GET readback of criteria and resolved contributor membership.

Returns sanitized counts only. Does not poll jobs, grant access, or interpret
root processing success as proof of a particular contributor job completing.
"""
from __future__ import annotations

import cap_direct_person as person
import cap_read
from cap_completion import verification_link
import cap_workflow as workflow
from cap_profile_inspection import parent_key


def member_pages(fetch, path):
    """Retain framework row identity without exposing or decoding opaque keys."""
    def page(query, remaining):
        data = fetch(path, {**query, "onlyData": "false", "fields": "personId,status"})
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            return data
        rows = []
        for row in data["items"]:
            person.require(isinstance(row, dict), "Malformed member row")
            context = row.get("@context")
            key = context.get("key") if isinstance(context, dict) else None
            person.require(isinstance(key, str) and bool(key.strip()), "Member context identity unavailable")
            person.identifier(row.get("personId"))
            person.require(isinstance(row.get("status"), str) and bool(row["status"]), "Missing member status")
            rows.append({"rowKey": key, "personId": row["personId"], "status": row["status"]})
        return {**data, "items": rows}
    result = cap_read.collect_listing(page, {"onlyData": "true", "fields": "rowKey,personId,status"},
        identity_fields=("rowKey",), fields=["rowKey", "personId", "status"])
    person.require(result["pagination_completed"], "Incomplete member collection; membership/absence unverified")
    return [{k: row[k] for k in ("personId", "status")} for row in result["items"]]


def assess(expected_ids, criteria, members, processing_status, baseline_preserved):
    """Pure comparison; inputs are complete, validated collections from observe."""
    person.require(isinstance(expected_ids, list) and bool(expected_ids), "Expected people are required")
    for pid in expected_ids:
        person.identifier(pid)
    person.require(len(set(expected_ids)) == len(expected_ids), "Expected people must be unique")
    person.require(type(baseline_preserved) is bool, "Explicit preservation result required")
    person.require(isinstance(criteria, list) and all(isinstance(r, dict) for r in criteria)
                   and isinstance(members, list) and all(isinstance(r, dict) for r in members),
                   "Validated contributor collections required")
    expected = set(expected_ids)
    criterion_counts = {pid: sum(r.get("sourceType") == "ORA_PERSON" and r.get("sourceId") == pid
                                 for r in criteria) for pid in expected}
    active = {row["personId"] for row in members if row.get("status") == "ORA_ACTIVE"}
    criteria_ok = all(count == 1 for count in criterion_counts.values())
    members_ok = expected <= active
    return {"expectedCount": len(expected), "criterionVerifiedCount": sum(n == 1 for n in criterion_counts.values()),
            "effectiveMemberCount": len(expected & active), "duplicateCriteriaCount": sum(n > 1 for n in criterion_counts.values()),
            "criteriaVerified": criteria_ok, "membershipVerified": members_ok,
            "baselinePreserved": baseline_preserved, "processingStatus": processing_status,
            "processingComplete": False, "jobCompletionVerified": False, "personaAccessVerified": False,
            "status": "observed" if criteria_ok and members_ok and baseline_preserved else "incomplete",
            "processingOutcome": "pending" if processing_status == "ORA_NEEDS_PROCESSING" else "uncorrelated",
            "missingCriterionCount": sum(n == 0 for n in criterion_counts.values()),
            "missingActiveMemberCount": len(expected - active),
            "writeEligible": False}


def observe(preview, *, project_root, get=None):
    final = preview["preview"]["finalData"]
    person.require(final.get("route") == "cap-person-loader-existing-v1", "Contributor loader preview required")
    return observe_selection(final['request'], final['inputs']['personIds'], final['observations'][0],
                             project_root=project_root, get=get)


def observe_selection(request, expected, previous, *, project_root, get=None):
    """Read a session's exact private selection without constructing an approval.

    The host separately verifies the accepted loader receipt/counts. This owner
    only compares this parent's criteria, effective members and original baseline.
    """
    nodes = {node["id"]: node for node in workflow.shared_plan()["task"]["nodes"]}
    person.require(nodes["CAP-SELECT"]["transitions"].get("person_verify") == "CAP-PDV-INPUT"
                   and nodes["CAP-PDV-INPUT"]["transitions"].get("passed") == "CAP-PDV-READ"
                   and nodes["CAP-PDV-READ"]["transitions"].get("observed") == "CAP-PDV-DONE"
                   and nodes["CAP-PDV-DONE"]["action_type"] == "terminal", "Member verification route unavailable")
    workflow.validate_read_request(request)
    workflow.configured_context(request)
    person.binding(project_root, request)
    person.require(isinstance(expected, list) and expected, "Expected people are required")
    for pid in expected:
        person.identifier(pid)
    person.require(len(set(expected)) == len(expected), "Expected people must be unique")
    # Reuse actual current root/criteria/person metadata checks, not saved keys.
    observed = person.inspect({**request, "person": {"kind": "person_id", "value": expected[0]}}, get=get)
    person.require(observed["status"] in {"no_op", "ready_for_preparation"}, "Readback parent/person unresolved")
    key, _ = parent_key({"@context": {"key": observed["canonicalKey"]}}, request["number"])
    members, root = read_members(request, key, get=get)
    prior = {r["criteriaId"]: r for r in previous["criteria"]}
    current = {r["criteriaId"]: r for r in observed["criteria"]}
    preserved = observed["baseline"] == previous["baseline"] and all(current.get(k) == v for k, v in prior.items())
    processing = root.get("processingStatus")
    # Only known public status codes leave the transient response boundary.
    if processing not in (None, "ORA_NEEDS_PROCESSING", "ORA_PROCESSING_SUCCEEDED", "ORA_PROCESSING_FAILED"):
        processing = None
    result = assess(expected, observed["criteria"], members, processing, preserved)
    result["paginationCompleted"] = True
    if result["status"] == "observed":
        result["verification_link"] = verification_link(request.get("host"))
    result["limitations"] = ["Account-visible; server-current effective date and selected/default language",
        "Reads are not a transactional snapshot", "Membership does not certify functional duty or persona access",
        "Root status is not a correlated contributor processing job result"]
    return result


def read_members(request, key, *, get=None):
    """Shared read-only collection contract; caller owns route and parent binding."""
    fetch = person.bounded_get(request, get)
    path = workflow.ROOT_PATH + "/" + key + "/child/contributorPersonList"
    desc = cap_read.resource_description(fetch(path + "/describe", {}), "contributorPersonList")
    attrs = desc.get("attributes", [])
    person.require(isinstance(attrs, list) and all(isinstance(a, dict) for a in attrs), "Malformed member metadata")
    mapping = {a.get("name"): a for a in attrs}
    person.require(len(mapping) == len(attrs), "Duplicate member attributes")
    fields = ("personId", "status")
    person.require(all(mapping.get(field, {}).get("type") == "string" for field in fields),
                   "Member person/status metadata unavailable on target")
    person.require(any(a.get("method") == "GET" for a in desc.get("collection", {}).get("actions", [])),
                   "Member collection GET unavailable")
    members = member_pages(fetch, path)
    root = fetch(workflow.ROOT_PATH + "/" + key,
                 {"onlyData": "true", "fields": "learningCatalogProfileNumber,processingStatus"})
    person.require(root.get("learningCatalogProfileNumber") == request["number"], "Processing parent mismatch")
    return members, root
