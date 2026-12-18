"""Exact person preflight for Catalog acceptance; never a membership grant.

The Category/Course person resolvers own workers reads. Core REST transport and
the active project/Run Book binding are reused; no alternate execution route.
"""
from datetime import date
import re

from community_create_resolver import SharedReads, VERSION


def validate_selection(person):
    for key in ("username", "PersonId", "PersonNumber"):
        if not isinstance(person.get(key), str) or not person[key].strip():
            raise ValueError(f"{key} must be a nonempty string")
    if any(not re.fullmatch(r"[0-9]+", person[k]) for k in ("PersonId", "PersonNumber")):
        raise ValueError("Person identifiers must be decimal strings")
    return person


def assess_person(person, page, *, as_of, assignments=None, read_error=None):
    """Assess a complete exact-ID result and separately supplied active evidence.

    Active status is never inferred from visibility or a successful HTTP GET.
    Assignment rows must come from that exact worker's returned child links.
    """
    validate_selection(person)
    today = date.fromisoformat(as_of)
    out = {**person, "input_status": "input_clarified", "identity_status": "blocked",
           "active_status": "not_run", "person_visibility": "not_run",
           "operation_authorization": "not_run", "mutation_approved": False}
    if read_error:
        return {**out, "person_visibility": "blocked", "reason": read_error}
    rows = page.get("items") if isinstance(page, dict) else None
    if (not isinstance(rows, list) or page.get("hasMore") is not False or len(rows) != 1
            or not isinstance(rows[0], dict)):
        return {**out, "reason": "Exactly one complete target-visible person result is required"}
    row = rows[0]
    out["observed_pair"] = {k: str(row.get(k)) for k in ("PersonId", "PersonNumber")}
    if any(str(row.get(k)) != person[k] for k in ("PersonId", "PersonNumber")):
        return {**out, "reason": "Returned PersonId/PersonNumber pair conflicts with the supplied pair"}
    out.update(identity_status="verified", person_visibility="verified", active_status="blocked")
    if not assignments or assignments.get("hasMore") is not False:
        return {**out, "reason": "Current assignment evidence is unavailable or incomplete"}
    active = []
    for assignment in assignments.get("items", []):
        try:
            start = date.fromisoformat(assignment["EffectiveStartDate"])
            end = date.fromisoformat(assignment["EffectiveEndDate"])
        except (KeyError, TypeError, ValueError):
            continue
        if start <= today <= end and assignment.get("AssignmentStatusType") == "ACTIVE":
            active.append(assignment)
    if not active:
        return {**out, "reason": "No current ACTIVE assignment was established"}
    return {**out, "active_status": "verified",
            "reason": "Exact pair, visibility and current active assignment verified; membership/assignment authorization remains separate"}


def assess_account(person, page):
    """Correlate the existing core SCIM account shape to the exact worker pair."""
    from catalog_identity import exact_user_roles, IdentityError
    validate_selection(person)
    try:
        # Reuse the core Catalog security reader's completeness/active checks.
        exact_user_roles(page, person["username"])
        account = page["Resources"][0]
        number = account.get("urn:scim:schemas:extension:fa:2.0:faUser", {}).get("workerInformation", {}).get("personNumber")
        return {"account_status": "verified", "returned_username": account["userName"],
                "worker_person_number": number,
                "username_person_correlation": "verified" if number == person["PersonNumber"] else "blocked"}
    except (IdentityError, KeyError, TypeError, AttributeError):
        return {"account_status": "blocked", "username_person_correlation": "blocked",
                "reason": "Exact active account or complete SCIM evidence is unavailable"}


class PersonReads(SharedReads):
    """Declared read-only person/security routes, bound by SharedReads preflight."""
    read_roots = (f"/hcmRestApi/resources/{VERSION}/workers", "/hcmRestApi/scim/Users")

    def worker(self, person):
        validate_selection(person)
        return self.get(self.read_roots[0], {"q": "PersonId=" + person["PersonId"], "limit": "2",
                                          "expand": "workRelationships.assignments"})

    def account(self, person):
        import json
        validate_selection(person)
        return self.get(self.read_roots[1], {"filter": "userName eq " + json.dumps(person["username"]), "count": "2"})
