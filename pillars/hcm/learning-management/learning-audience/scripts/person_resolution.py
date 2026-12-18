"""Learning Audience person identity rules; no transport or instructor eligibility."""
from __future__ import annotations

import copy
import hashlib
import json
import re

PERSON_FIELDS = ("PersonId", "DisplayName", "PersonNumber", "DepartmentName",
                 "LocationName", "AssignmentStatusType", "WorkEmailAddress")
SEARCH_FIELDS = ",".join((*PERSON_FIELDS[:5], "JobName", "BusinessUnitName",
                          "AssignmentStatusType", "WorkEmailAddress"))
# Audience-specific workersLov finder supplied by the user on 2026-10-05.
WORKER_FINDER = ("findByWord;AssignmentType=E C N,PrimaryAssignmentOnly=true,"
                 "AssignmentStatusType=ACTIVE SUSPENDED,DataSecurityPrivilege=WlfLearningAssigneeByAdmin,"
                 "FilterAttributes=DisplayName JobName WorkEmailAddress PersonNumber")
KINDS = frozenset({"person_id", "person_number", "email", "username", "full_name", "partial_name"})


class PersonResolutionError(ValueError):
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)


def fail(code, message):
    raise PersonResolutionError(code, message)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,18}", value):
        fail("input_validation", "Person IDs must be digit strings of at most 18 digits; never coerce floating-point IDs.")
    return value


def search_text(value):
    if not isinstance(value, str) or not value.strip():
        fail("input_validation", "Supply a person identifier or a person search request.")
    value = value.strip()
    if any(ord(c) < 32 for c in value) or any(c in value for c in ",;=|%\\") or "://" in value:
        fail("input_validation", "Unsupported finder delimiter; use an exact person ID instead.")
    return value


def email_address(value):
    """Conservative work-email input; preserve case and never infer an account."""
    if not isinstance(value, str) or any(ord(c) < 32 or ord(c) == 127 for c in value):
        fail("input_validation", "Supply an exact work email address or use a person ID or person number.")
    value = value.strip()
    local = r"[A-Za-z0-9_+'-]+(?:\.[A-Za-z0-9_+'-]+)*"
    label = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    if (len(value) > 240 or not re.fullmatch(local + "@" + label + r"(?:\." + label + r")+", value)
            or len(value.partition("@")[0]) > 64):
        fail("input_validation", "Supply an exact work email address or use a person ID or person number.")
    return value


def normalize_reference(value):
    if isinstance(value, dict) and value.get("kind") == "name":
        value = {**value, "kind": "partial_name"}
    if not isinstance(value, dict) or set(value) != {"kind", "value"} or value["kind"] not in KINDS:
        fail("input_validation", "Person requires one explicit supported kind and value.")
    kind, text = value["kind"], value["value"]
    if kind == "person_id":
        text = identifier(text)
    elif kind == "email":
        text = email_address(text)
    elif kind == "username":
        if not isinstance(text, str) or not text.strip() or any(ord(c) < 32 for c in text):
            fail("input_validation", "Username must be nonblank text without control characters.")
        text = text.strip()
    else:
        text = search_text(text)
    return {"kind": kind, "value": text}


def normalize_manager_references(person):
    refs = person.get("alternatives") if isinstance(person, dict) and set(person) == {"alternatives"} else None
    order = ["person_id", "partial_name", "person_number", "email", "username"]
    if not isinstance(refs, list) or not refs or len(refs) > 5:
        fail("input_validation", "Manager alternatives require one to five ordered references.")
    refs = [normalize_reference(ref) for ref in refs]
    kinds = [ref["kind"] for ref in refs]
    if any(kind not in order for kind in kinds) or len(set(kinds)) != len(kinds) or kinds != sorted(kinds, key=order.index):
        fail("input_validation", "Manager references must follow spreadsheet column order without duplicates.")
    return {"alternatives": refs}


def worker_query(kind, value):
    ref = normalize_reference({"kind": kind, "value": value})
    kind = ref["kind"]
    query = {"finder": WORKER_FINDER, "fields": SEARCH_FIELDS, "onlyData": "true"}
    if kind == "person_id":
        query["q"] = "PersonId=" + ref["value"]
    elif kind in {"person_number", "full_name", "partial_name", "email"}:
        query["finder"] += ",SearchTerms=" + ref["value"]
    else:
        fail("unsupported", "Use the dedicated username lookup route.")
    return query


def username_query(value):
    ref = normalize_reference({"kind": "username", "value": value})
    return {"q": "Username='" + ref["value"].replace("'", "''") + "'",
            "fields": "Username,PersonId,PersonNumber,SuspendedFlag", "onlyData": "true"}


def email_query(value):
    return worker_query("email", value)


def person_view(item):
    if not isinstance(item, dict):
        fail("fusion_api", "Person response is not an object.")
    key = item.get("PersonId")
    if type(key) is int:
        key = str(key)
    try:
        identifier(key)
    except PersonResolutionError:
        fail("fusion_api", "Person response has an invalid identity; validation is incomplete.")
    result = {field: item.get(field) for field in PERSON_FIELDS}
    result["PersonId"] = key
    number = result.get("PersonNumber")
    if number is not None and (not isinstance(number, str) or not number.strip()
                               or any(ord(c) < 32 or ord(c) == 127 for c in number)):
        fail("fusion_api", "Person response has an invalid person number; identity is unverified.")
    return result


def unique_people(items):
    by_id = {}
    for item in items:
        person = person_view(item)
        # Numeric aliases must not appear to be distinct identities. Preserve
        # supplied digits in output, but reject conflicting representations.
        key = str(int(person["PersonId"]))
        if key in by_id and by_id[key] != person:
            fail("ambiguous", "Conflicting person/assignment rows; narrow the lookup.")
        by_id[key] = person
    return list(by_id.values())


def candidate_set(search, items, *, complete, context):
    people = unique_people(items)
    body = {"search": search_text(search), "context": copy.deepcopy(context),
            "complete": complete is True, "people": people}
    return {**body, "version": fingerprint(body),
            "candidates": [{"label": "C" + str(i + 1), **p} for i, p in enumerate(people)],
            "status": ("partial" if complete is not True else
                       "selection_required" if people else "no_accessible_candidates")}


def select_candidate(candidates, version, label, context):
    body = {k: candidates[k] for k in ("search", "context", "complete", "people")}
    if candidates.get("version") != version or fingerprint(body) != version or body["context"] != context:
        fail("stale_selection", "Candidate set or environment changed; repeat discovery and selection.")
    displayed = [{"label": "C" + str(i + 1), **p} for i, p in enumerate(body["people"])]
    if candidates.get("candidates") != displayed:
        fail("stale_selection", "Displayed candidates changed; repeat discovery and selection.")
    if not body["complete"]:
        fail("partial", "Discovery was incomplete; narrow the search before selecting.")
    if not isinstance(label, str) or not re.fullmatch(r"C[1-9][0-9]*", label):
        fail("selection_required", "Select an explicit candidate label, even for a single candidate.")
    index = int(label[1:]) - 1
    if index >= len(body["people"]):
        fail("selection_required", "Candidate label is not in this result set.")
    return body["people"][index]["PersonId"]


def resolve_exact(person_input, items, *, complete):
    ref = normalize_reference(person_input)
    if complete is not True:
        fail("partial", "Incomplete lookup cannot establish person uniqueness.")
    if ref["kind"] == "username":
        matches = [row for row in items if isinstance(row, dict) and
                   isinstance(row.get("Username"), str) and row["Username"].casefold() == ref["value"].casefold()]
        if len(matches) != 1:
            fail("no_match" if not matches else "ambiguous", "Username must resolve exactly one account.")
        return {**person_view(matches[0]), "Username": matches[0]["Username"],
                "SuspendedFlag": matches[0].get("SuspendedFlag")}
    if ref["kind"] == "email":
        # findByWord also searches names, jobs and numbers. Only literal email
        # equality establishes identity after all pages have been collected.
        matches = []
        for row in items:
            if not isinstance(row, dict) or "WorkEmailAddress" not in row:
                fail("fusion_api", "Work-email lookup returned incomplete email evidence; identity is unverified.")
            email = row["WorkEmailAddress"]
            if email is not None and (not isinstance(email, str) or len(email) > 240
                    or any(ord(c) < 32 or ord(c) == 127 for c in email)):
                fail("fusion_api", "Work-email lookup returned incomplete email evidence; identity is unverified.")
            person = person_view(row)
            if email == ref["value"]:
                matches.append(person)
        matches = unique_people(matches)
        if len(matches) != 1:
            fail("no_match" if not matches else "ambiguous",
                 "Work email must resolve one accessible person; correct it or use a person ID or person number.")
        return matches[0]
    field = {"person_id": "PersonId", "person_number": "PersonNumber", "full_name": "DisplayName"}.get(ref["kind"])
    if field is None:
        fail("selection_required", "Partial names require explicit selection then a fresh ID lookup.")
    # Person numbers and names retain literal equality; no guessed fuzzy identity.
    matches = [p for p in unique_people(items)
               if (int(p[field]) == int(ref["value"]) if field == "PersonId"
                   else p[field] == ref["value"])]
    if len(matches) != 1:
        fail("no_match" if not matches else "ambiguous", "Exact lookup must resolve one accessible person.")
    return matches[0]
