#!/usr/bin/env python3
"""Instructor business rules only. Python 3.11+. No authentication or I/O."""
from __future__ import annotations

import copy
import hashlib
import json
import re

TASK_CODE = "CUSTOM_MANAGE_INSTRUCTORS"
BUSINESS_OBJECT = "learningInstructors"
MAX_ROWS = 20  # Local execution bound, not a Fusion product limit.
PERSON_FIELDS = ("PersonId", "DisplayName", "PersonNumber", "DepartmentName",
                 "LocationName", "AssignmentStatusType")
KINDS = {"person_number", "person_id", "full_name", "partial_name", "email"}


class InstructorError(ValueError):
    """Safe diagnostic: never embed a person value, response body, or token."""
    def __init__(self, code, message, *, existing_instructors=None):
        self.code = code
        self.existing_instructors = existing_instructors
        super().__init__(message)


def fail(code, message):
    raise InstructorError(code, message)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+", value):
        fail("input_validation", "Person IDs must be digit strings; never coerce floating-point IDs.")
    return value


def search_text(value):
    if not isinstance(value, str) or not value.strip():
        fail("input_validation", "Supply a person identifier or a person search request.")
    value = value.strip()
    # Finder delimiters have no source-verified escaping contract. Do not guess one.
    if any(ord(c) < 32 for c in value) or any(c in value for c in ",;=|%\\") or "://" in value:
        fail("input_validation", "Unsupported finder delimiter; use an exact person ID instead.")
    return value


def normalize_request(value):
    if not isinstance(value, dict) or set(value) != {"operation", "rows"}:
        fail("input_validation", "Request requires only operation and rows.")
    if value["operation"] != "create":
        fail("unsupported", "Only standalone instructor creation is in scope.")
    rows = value["rows"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_ROWS:
        fail("input_validation", "Supply between one and twenty instructor rows.")
    result, seen = [], set()
    for row in rows:
        if (not isinstance(row, dict) or not {"row_id", "person", "provenance"} <= set(row)
                or set(row) - {"row_id", "person", "provenance", "trainingSupplier", "setId", "set"}):
            fail("unsupported", "Rows accept person, optional supplier and one Set selector.")
        label = row["row_id"]
        if not isinstance(label, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", label) or label in seen:
            fail("input_validation", "Each row needs a unique stable row_id.")
        seen.add(label)
        if row["provenance"] != "user_supplied":
            fail("input_validation", "Do not infer a person from department, job, or context.")
        person = row["person"]
        if not isinstance(person, dict) or set(person) != {"kind", "value"} or person["kind"] not in KINDS:
            fail("input_validation", "Person needs one supported kind and value.")
        kind = person["kind"]
        if kind == "email":
            fail("unverified_contract", "Email resolution is unverified; ask for name, person number, or person ID.")
        text = identifier(person["value"]) if kind == "person_id" else search_text(person["value"])
        result.append({"row_id": label, "provenance": "user_supplied", "person": {"kind": kind, "value": text}})
        if 'setId' in row:
            result[-1]['setId'] = identifier(row['setId'])
        if 'set' in row:
            if 'setId' in row:
                fail('input_validation', 'Supply either set or setId, not both.')
            selector = row['set']
            if (not isinstance(selector, dict) or set(selector) != {'kind', 'value'}
                    or selector['kind'] not in {'set_id', 'set_code', 'set_name', 'name_or_code'}
                    or not isinstance(selector['value'], str) or not selector['value'].strip()
                    or any(ord(c) < 32 for c in selector['value'])):
                fail('input_validation', 'Set requires a supported kind and nonblank string value.')
            text = selector['value'].strip()
            if selector['kind'] == 'set_id':
                identifier(text)
            result[-1]['set'] = {'kind': selector['kind'], 'value': text}
        if "trainingSupplier" in row:
            supplier = row["trainingSupplier"]
            if (not isinstance(supplier, dict) or set(supplier) != {"kind", "value"}
                    or supplier["kind"] not in {"supplier_id", "supplier_number", "full_name"}):
                fail("input_validation", "Supplier requires an exact supplier_id, supplier_number or full_name.")
            result[-1]["trainingSupplier"] = {"kind": supplier["kind"], "value":
                identifier(supplier["value"]) if supplier["kind"] == "supplier_id" else search_text(supplier["value"])}
    return {"operation": "create", "rows": result}


def resolve_supplier(supplied, items, *, complete):
    """Resolve an exact accessible supplier; never choose between duplicate titles."""
    if complete is not True:
        fail("partial", "Incomplete supplier lookup cannot establish uniqueness.")
    field = {"supplier_id": "trainingSupplierId", "supplier_number": "trainingSupplierNumber",
             "full_name": "trainingSupplierTitle"}.get(supplied.get("kind"))
    if field is None:
        fail("input_validation", "Unsupported supplier identifier.")
    matches = [item for item in items if str(item.get(field, "")) == supplied["value"]]
    if len(matches) != 1:
        fail("no_match" if not matches else "ambiguous", "Supplier must resolve to one accessible exact match; refine or skip.")
    item = matches[0]
    if item.get("trainingSupplierStatus") != "ORA_ACTIVE":
        fail("unverified_contract", "Supplier must have verified active status; refine or skip.")
    return {"trainingSupplierId": identifier(str(item.get("trainingSupplierId", ""))),
            **{key: item.get(key) for key in ("trainingSupplierNumber", "trainingSupplierTitle", "trainingSupplierStatus")}}


def discover_supplier(supplied, items, *, complete):
    """Offer partial name/number matches; creation still requires an exact selection."""
    if complete is not True:
        fail("partial", "Incomplete supplier lookup cannot establish matching candidates.")
    if supplied.get("kind") != "full_name":
        return {"status": "resolved", "supplier": resolve_supplier(supplied, items, complete=True)}
    query = search_text(supplied['value'])
    exact = [item for item in items if str(item.get('trainingSupplierTitle', '')) == query]
    if len(exact) == 1:
        return {"status": "resolved", "supplier": resolve_supplier(supplied, items, complete=True)}
    candidates = []
    for item in items:
        if any(query.casefold() in str(item.get(key) or '').casefold()
               for key in ('trainingSupplierTitle', 'trainingSupplierNumber')):
            candidates.append({key: item.get(key) for key in (
                'trainingSupplierId', 'trainingSupplierTitle', 'trainingSupplierNumber', 'trainingSupplierStatus')})
    candidates.sort(key=lambda item: (str(item.get('trainingSupplierTitle') or '').casefold(),
                                      str(item.get('trainingSupplierId') or '')))
    return {'status': 'selection_required' if candidates else 'no_match',
            'query': query, 'candidates': candidates, 'complete': True,
            'message': 'Select an active supplier by ID or number; partial matches never authorize association.'
                       if candidates else 'No matching accessible suppliers; refine the search or Skip.'}


def person_view(item):
    if not isinstance(item, dict):
        fail("fusion_api", "Person response is not an object.")
    key = item.get("PersonId")
    # Fusion JSON may encode IDs as integers. Preserve strings and leading zeros.
    if type(key) is int:
        key = str(key)
    identifier(key)
    result = {field: item.get(field) for field in PERSON_FIELDS}
    result["PersonId"] = key
    return result


def unique_people(items):
    by_id = {}
    for item in items:
        person = person_view(item)
        key = person["PersonId"]
        if key in by_id and by_id[key] != person:
            fail("ambiguous", "Conflicting person/assignment rows; narrow the lookup.")
        by_id[key] = person
    return list(by_id.values())


def candidate_set(search, items, *, complete, context):
    """Keep this result in private runtime memory/storage, never project records."""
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
    return body["people"][index]["PersonId"]  # Must be freshly resolved before proposal.


def resolve_exact(person_input, items, *, complete):
    if complete is not True:
        fail("partial", "Incomplete lookup cannot establish person uniqueness.")
    fields = {"person_id": "PersonId", "person_number": "PersonNumber", "full_name": "DisplayName"}
    field = fields.get(person_input["kind"])
    if field is None:
        fail("selection_required", "Partial names require explicit selection then a fresh ID lookup.")
    # Literal equality: no undocumented case folding or fuzzy identity decisions.
    matches = [p for p in unique_people(items) if p[field] == person_input["value"]]
    if len(matches) != 1:
        fail("no_match" if not matches else "ambiguous", "Exact lookup must resolve one accessible person.")
    if matches[0]["AssignmentStatusType"] != "ACTIVE":
        fail("unverified_contract", "Only verified ACTIVE assignments qualify; suspended/inactive semantics remain unresolved.")
    return matches[0]


def ensure_no_existing(person_id, items, *, complete):
    identifier(person_id)
    if complete is not True:
        fail("partial", "Incomplete instructor lookup cannot establish absence.")
    for item in items:
        if not isinstance(item, dict) or str(item.get("personId", "")) != person_id:
            fail("fusion_api", "Instructor lookup returned an unexpected person identity.")
    if items:
        # Whitelist resource identity/status; never return full person records.
        existing = [{key: item.get(key) if isinstance(item.get(key), (str, int))
                     and not isinstance(item.get(key), bool) else None
                     for key in ("instructorId", "instructorNumber", "instructorStatus")}
                    for item in items]
        raise InstructorError("duplicate", "An accessible instructor already exists for this person; use the existing resource or change the person. No create is allowed.",
                              existing_instructors=existing)


def build_proposal(request, resolved_rows, *, environment, version, configuration=None):
    request = normalize_request(request)
    if type(version) is not int or version < 1 or not isinstance(environment, dict) or not environment:
        fail("input_validation", "Require a positive proposal version and verified target context.")
    if len(resolved_rows) != len(request["rows"]):
        fail("input_validation", "Every requested row must have a resolution; do not silently omit rows.")
    people, rows = set(), []
    for original, resolved in zip(request["rows"], resolved_rows):
        if resolved.get("row_id") != original["row_id"]:
            fail("input_validation", "Resolved row order/identity does not match the request.")
        person = person_view(resolved["person"])
        supplied = original["person"]
        if supplied["kind"] == "partial_name":
            selection = resolved.get("selection", {})
            if not {"candidates", "version", "label", "context"} <= set(selection):
                fail("selection_required", "A partial-name row needs its explicit version-bound selection.")
            chosen = select_candidate(selection["candidates"], selection["version"], selection["label"], selection["context"])
            if chosen != person["PersonId"] or selection["candidates"]["search"] != supplied["value"] or selection["context"] != environment:
                fail("stale_selection", "Selected person/search/target does not match the proposal.")
        else:
            resolve_exact(supplied, [person], complete=True)
        if person["AssignmentStatusType"] != "ACTIVE":
            fail("unverified_contract", "Non-active assignment creation is not enabled.")
        if person["PersonId"] in people:
            fail("duplicate", "Multiple input rows resolve to the same person.")
        people.add(person["PersonId"])
        rows.append({"row_id": original["row_id"], "person": person, "action": "create",
                     "inputs": {"personId": person["PersonId"]}, "trainingSupplier": None})
        if configuration is not None:
            if (configuration.get('status') != 'configuration_validated'
                    or configuration.get('origin') != environment.get('origin')
                    or configuration.get('environment') != environment.get('environment')):
                fail('configuration', 'Set configuration must match the proposal target.')
            if configuration.get('setFiltering') == 'enabled':
                if configuration.get('setLoaderAttribute') != 'setId':
                    fail('configuration', 'Registered Set loader mapping is required.')
                from instructor_endpoints import resource_sets
                try:
                    choices = configuration['accessibleSets']
                    resource_sets.require_accessible_sets(choices)
                    selected_id = original.get('setId')
                    if 'set' in original:
                        selector = original['set']
                        fields = {'set_id': ('SetId',), 'set_code': ('SetCode',),
                                  'set_name': ('SetName',), 'name_or_code': ('SetName', 'SetCode')}[selector['kind']]
                        matches = [item for item in choices['items']
                                   if any(str(item.get(field, '')) == selector['value'] for field in fields)]
                        if len(matches) != 1:
                            fail('selection_required', 'Set must resolve to one accessible exact match; select its ID.')
                        selected_id = str(matches[0]['SetId'])
                    chosen = resource_sets.selected_set(choices, selected_id)
                except (KeyError, ValueError):
                    fail('selection_required', 'Select an accessible Set for every instructor row.')
                rows[-1]['inputs']['setId'] = str(chosen['SetId'])
            elif configuration.get('setFiltering') != 'disabled' or {'setId', 'set'} & original.keys():
                fail('configuration', 'Set input conflicts with the current filtering decision.')
        elif {'setId', 'set'} & original.keys():
            fail('configuration', 'Resolve Set access and loader mapping before preparing the proposal.')
        if "trainingSupplier" in original:
            evidence = resolved.get("supplierLookup", {})
            if evidence.get("environment") != environment:
                fail("target_mismatch", "Supplier resolution must match the proposal target.")
            supplier = resolve_supplier(original["trainingSupplier"], evidence.get("items", []),
                                        complete=evidence.get("complete"))
            rows[-1]["trainingSupplier"] = supplier
            rows[-1]["inputs"]["trainingSupplierId"] = supplier["trainingSupplierId"]
        elif resolved.get("supplierLookup"):
            fail("input_validation", "Do not add a supplier that was not requested.")
    body = {"taskCode": TASK_CODE, "businessObject": BUSINESS_OBJECT, "operation": "create",
            "version": version, "environment": copy.deepcopy(environment),
            "requestFingerprint": fingerprint(request), "rows": rows,
            "readiness": "draft_not_load_approval"}
    return {**body, "fingerprint": fingerprint(body)}


def verify_proposal(proposal):
    body = {k: v for k, v in proposal.items() if k != "fingerprint"}
    if proposal.get("fingerprint") != fingerprint(body):
        fail("stale_proposal", "Proposal changed; prepare a new version and preview.")
    if body.get("taskCode") != TASK_CODE or body.get("businessObject") != BUSINESS_OBJECT or body.get("operation") != "create":
        fail("unsupported", "This handoff is only for instructor creation.")
    return body


def verify_readback(person_id, items, *, complete, expected_supplier_id=None, expected_set_id=None):
    identifier(person_id)
    if complete is not True:
        return {"status": "partial", "verified": False, "count": len(items)}
    if len(items) != 1:
        return {"status": "no_accessible_match" if not items else "ambiguous", "verified": False, "count": len(items)}
    item = items[0]
    if str(item.get("personId", "")) != person_id:
        fail("fusion_api", "Readback person identity does not match the attempted row.")
    missing = [k for k in ("instructorId", "instructorNumber", "trainingSupplierId", "instructorStatus") if k not in item or (item[k] is None and k != "trainingSupplierId")]
    invalid = []
    if not (isinstance(item.get("instructorNumber"), str) and item["instructorNumber"].strip()):
        invalid.append("instructorNumber")
    resource_id = item.get("instructorId")
    if not ((type(resource_id) is int and resource_id > 0) or
            (isinstance(resource_id, str) and re.fullmatch(r"[0-9]{1,30}", resource_id) and int(resource_id) > 0)):
        invalid.append("instructorId")
    if item.get("instructorStatus") not in ("ORA_ACTIVE", "ORA_INACTIVE"):
        invalid.append("instructorStatus")
    supplier_absent = "trainingSupplierId" in item and item["trainingSupplierId"] is None
    if expected_supplier_id is not None:
        identifier(expected_supplier_id)
    supplier_matches = supplier_absent if expected_supplier_id is None else str(item.get("trainingSupplierId")) == expected_supplier_id
    set_matches = expected_set_id is None or str(item.get('setId')) == identifier(expected_set_id)
    verified = not missing and not invalid and supplier_matches and set_matches
    return {"status": "verified_root" if verified else "verification_pending",
            "verified": verified,
            "count": 1, "missingFields": missing, "invalidFields": invalid, "supplierAbsent": supplier_absent,
            "supplierMatches": supplier_matches,
            "setMatches": set_matches,
            "profile": {k: item.get(k) for k in ("instructorId", "instructorNumber", "instructorStatus")},
            "schedulingAvailability": "not_verified"}
