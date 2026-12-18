"""One Draft Course: generated/custom number and unique-title baseline.

Fusion-enforced Course title uniqueness is the functional-owner contract
confirmed 2026-10-09. This module never writes or authorizes a load.
"""
from copy import deepcopy
import time

from catalog_access import assess_access, binding, validate_envelope
from catalog_component_contract import assess as component_assess
from community_create_resolver import attributes, resource, ResolutionError
from community_registration_contract import resolve_parent_post
import course_child_eligibility as children
import course_fields as extended

ROOT = "learningCourses"
PROVIDER = children.PROVIDER
SOURCE = "course_parent_create.collect_observation"
TITLE_CONTRACT = "fusion_enforced_unique_course_title_20261009"
FIELDS = ("learningItemTitle", "learningItemType", "learningItemStatus",
          "learningItemVisibility", "learningItemCatalogProfileNumber",
          "learningItemShortDescription", "learningItemLongDescription")
SUPPORTED = set(FIELDS) | extended.FIELDS | {'learningItemNumber', 'learningItemFormat',
    'learningItemMinimumEffortInSeconds', 'learningItemMaximumEffortInSeconds',
    'courseDefaultCapacityEnabled', 'courseDefaultCapacityMinimum', 'courseDefaultCapacityMaximum',
    'courseDefaultWaitlistEnabled', 'courseDefaultWaitlistMaximumEnabled', 'courseDefaultWaitlistMaximum', 'courseDefaultWaitlistRule'}
IDENTITY_FIELDS = ("learningItemId", "learningItemNumber", "learningItemTitle", "learningItemType")
MAX_PAGES = 20
PAGE_SIZE = 100
MAX_SECONDS = 30


def applies(request):
    if request.get("task") != "manage-courses" or request.get("operation") != "create":
        return False
    inputs = request.get("inputs", {})
    if not isinstance(inputs, dict):
        return True  # Invalid intent must fail, not opt out of the gate.
    return not children.applies(request)


def proposed(request):
    inputs = request.get("inputs")
    if (not applies(request) or request.get("execution_route", "data_loader") != "data_loader"
            or not isinstance(inputs, dict) or not inputs
            or set(inputs) - SUPPORTED - {extended.INTENT} or request.get("rows") or request.get("activityRows")
            or request.get('object_key') or request.get('object_id')
            or not isinstance(request.get("row_id"), str) or not request["row_id"].strip()):
        raise ValueError("Parent-only create requires one new Course with supported fields and no activities")
    inputs = deepcopy(inputs)
    normalized, _ = extended.normalized(inputs, {extended.INSTRUCTORS: None})
    inputs.pop(extended.INTENT, None)
    inputs.update(normalized)
    for key in set(inputs) - extended.FIELDS:
        if type(inputs[key]) is int and key not in FIELDS:
            inputs[key] = str(inputs[key])
    if (inputs.get("learningItemType") != "ORA_COURSE"
            or inputs.get("learningItemStatus") != "ORA_DRAFT"
            or inputs.get("learningItemVisibility") not in ("PUBLIC", "PRIVATE")
            or not set(FIELDS[:5]) <= set(inputs)
            or any(not isinstance(v, str) or not v.strip() or v == '#NULL' or any(c in v for c in "|\r\n\x00")
                   for v in inputs.values())):
        raise ValueError("Supply the exact title, Course type, Draft status, Public or Private visibility and CAP")
    title_query(inputs["learningItemTitle"])
    if inputs.get('learningItemFormat', 'ORA_COURSE') != 'ORA_COURSE':
        raise ValueError('Only target-confirmed ORA_COURSE format is supported')
    if 'learningItemNumber' in inputs:
        children.number(inputs['learningItemNumber'])
    children.number(inputs["learningItemCatalogProfileNumber"])
    if request.get("cap_number") != inputs["learningItemCatalogProfileNumber"]:
        raise ValueError("Course CAP payload differs from the selected CAP readiness input")
    return {**deepcopy(inputs), "RestAction": "POST"}


def title_query(title, offset=0):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("An exact Course title is required")
    if any(c in "'\\" or ord(c) < 32 or ord(c) == 127 for c in title):
        raise ValueError("Course title query escaping is unsupported for quotes, backslashes or control characters")
    return {"q": "learningItemTitle='" + title + "'", "fields": ",".join(IDENTITY_FIELDS),
            "onlyData": "true", "limit": str(PAGE_SIZE), "offset": str(offset)}


def verify_describe(describe):
    root = resource(describe, ROOT)
    matches = [a for a in root.get("attributes", []) if a.get("name") == "learningItemTitle"]
    if (len(matches) != 1 or matches[0].get("queryable") is not True
            or not any(a.get("method") == "GET" and not a.get("header")
                       for a in root.get("collection", {}).get("actions", []))):
        raise ValueError("Current Course Describe must advertise queryable title and collection GET")


def page_rows(pages, title, *, complete=True):
    if not isinstance(pages, list) or not 1 <= len(pages) <= MAX_PAGES:
        raise ValueError("Complete bounded Course title pages are required")
    rows, ids, numbers, offset = [], set(), set(), 0
    for index, page in enumerate(pages):
        if (not isinstance(page, dict) or not isinstance(page.get("items"), list)
                or type(page.get("hasMore")) is not bool or type(page.get("offset")) is not int
                or page["offset"] != offset or type(page.get("count")) is not int
                or page["count"] != len(page["items"]) or not 0 <= page["count"] <= PAGE_SIZE
                or type(page.get("limit")) is not int or page["limit"] != PAGE_SIZE
                or page["hasMore"] and not page["count"]
                or index < len(pages) - 1 and not page["hasMore"]):
            raise ValueError("Course title pagination is incomplete or inconsistent")
        for item in page["items"]:
            if (not isinstance(item, dict) or item.get("learningItemTitle") != title
                    or item.get("learningItemType") != "ORA_COURSE"):
                raise ValueError("Course title query returned a non-exact title or wrong type")
            identity, number = children.item_id(item.get("learningItemId")), children.number(item.get("learningItemNumber"))
            if identity in ids or number in numbers:
                raise ValueError("Course title pages repeat a generated identity")
            ids.add(identity); numbers.add(number)
            rows.append({k: item[k] for k in IDENTITY_FIELDS})
        offset += page["count"]
    if complete and pages[-1]["hasMore"]:
        raise ValueError("Course title pagination has not completed")
    return rows


def search(reads, title, *, clock=time.monotonic):
    pages, offset, started = [], 0, clock()
    for _ in range(MAX_PAGES):
        if clock() - started >= MAX_SECONDS:
            raise ValueError("Course title read budget exhausted")
        page = reads.get(children.COURSES, title_query(title, offset))
        if clock() - started >= MAX_SECONDS:
            raise ValueError("Course title read budget exhausted")
        pages.append({k: deepcopy(page.get(k)) for k in ("items", "offset", "count", "limit", "hasMore")})
        page_rows(pages, title, complete=False)
        if not page["hasMore"]:
            page_rows(pages, title)
            return pages
        offset += page["count"]
    raise ValueError("Course title page budget exhausted")


def require_reads(request, envelope, reads, now=None):
    if not validate_envelope(request, envelope, now):
        raise ValueError("Fresh request-bound authorization evidence is required")
    if any(request[k] != getattr(reads, k) for k in ("environment", "host", "runbook_ref")):
        raise ValueError("Course reader differs from the selected target or Run Book")
    read_request = {**request, "operation": "read"}
    read_evidence = {**envelope, "binding": binding(read_request)}
    if assess_access(read_request, read_evidence, now)["status"] != "satisfied":
        raise ValueError("Independent Course read access is required")


def collect_observation(request, envelope, schema, registration, describe, reads, now=None):
    fact = {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
            "provider": PROVIDER, "source": SOURCE, "title_contract": TITLE_CONTRACT}
    try:
        parent = proposed(request)
        require_reads(request, envelope, reads, now)
        verify_describe(describe)
        resolve_parent_post(schema, registration, ROOT, "ORA_HCM_REST")
        if schema.discriminator != ROOT or schema.schema_source != "UCM_TEMPLATE":
            raise ValueError("Current exact Course UCM template is required")
        payload = {k: v for k, v in parent.items() if k != "RestAction"}
        root_attrs = resource(describe, ROOT).get('attributes', [])
        if any(sum(a.get('name') == key for a in root_attrs) != 1 for key in payload):
            raise ValueError('CRS-MAPPING: ambiguous or missing current field metadata')
        checked = component_assess("manage-courses", ROOT, "create", payload, describe, schema)
        if checked["status"] != "eligible_for_task_validation":
            raise ValueError("Requested Course fields lack current create mapping")
        columns = list(schema.sections_by_discriminator[ROOT].attribute_names)
        if len(columns) != len(set(columns)) or not set(parent) | {"learningItemNumber"} <= set(columns):
            raise ValueError("Current Course template columns are incomplete or ambiguous")
        fact.update(describe=deepcopy(describe), query=title_query(parent["learningItemTitle"]),
                    pages=search(reads, parent["learningItemTitle"]), columns=columns,
                    rest_attributes=attributes(resource(describe, ROOT)), payload=payload,
                    registration_id=str(schema.business_object_id))
        if 'learningItemNumber' in parent:
            verify_number_mapping(schema, describe)
            fact['number_matches'] = reads.pages(children.COURSES, {'finder': 'findByLearningItemNumber;learningItemNumber=' + parent['learningItemNumber']})
            fact['custom_number_mapping'] = True
        for attr in schema.attributes[ROOT]:
            key = attr.get('AttributeName')
            if key in fact['rest_attributes'] and attr.get('DataLength') is not None:
                fact['rest_attributes'][key]['loaderLength'] = attr['DataLength']
        fact['owner_findings'] = {k: deepcopy(v) for k, v in envelope.get('foundations', {}).items() if k in ('field_references', 'field_semantics')}
        fact['instructor_delta'] = extended.normalized(request['inputs'], {extended.INSTRUCTORS: None})[1]
        import course_field_update as fields
        root = resource(describe, ROOT)
        fact['lookups'] = {}
        # The established required create fields retain their existing owner gates.
        for field in fields.lookup_values({k: v for k, v in parent.items() if k not in FIELDS[:5]}, {}, root):
            href = fields.lookup_href(request, root, field)
            typ = fields.lookup_type(root, field)
            definition = f'/fscmRestApi/resources/{fields.VERSION}/commonLookups/{typ}/child/lookupCodes'
            fact['lookups'][field] = {'href': href, 'type': typ,
                'pages': fields.pages(reads, href, ('LookupCode', 'LookupType')),
                'definitions': fields.pages(reads, definition, ('LookupCode', 'EnabledFlag', 'StartDateActive', 'EndDateActive'))}
    except (ValueError, ResolutionError, KeyError, TypeError, AttributeError) as exc:
        fact["reason"] = str(exc)
    return fact


def assess(request, fact, now=None):
    try:
        parent = proposed(request)
        if (not validate_envelope(request, fact, now) or fact.get("provider") != PROVIDER
                or fact.get("source") != SOURCE or fact.get("title_contract") != TITLE_CONTRACT):
            raise ValueError("Collect current parent-only Course identity-recovery evidence")
        if fact.get("reason"):
            raise ValueError(fact["reason"])
        verify_describe(fact.get("describe"))
        if (fact.get("query") != title_query(parent["learningItemTitle"])
                or fact.get("payload") != {k: v for k, v in parent.items() if k != "RestAction"}
                or not fact.get("registration_id") or not isinstance(fact.get("rest_attributes"), dict)):
            raise ValueError("Course title or mapping evidence differs from retained intent")
        columns = fact.get("columns")
        if (not isinstance(columns, list) or any(not isinstance(c, str) for c in columns)
                or len(columns) != len(set(columns)) or not set(parent) | {"learningItemNumber"} <= set(columns)):
            raise ValueError("Complete current Course template is required")
        matches = page_rows(fact.get("pages"), parent["learningItemTitle"])
        if matches:
            return {"status": "missing", "reason": "Course title already exists; do not create, rename or reuse automatically", "matches": matches}
        if 'learningItemNumber' in parent:
            number_matches = fact.get('number_matches')
            if not isinstance(number_matches, list) or fact.get('custom_number_mapping') is not True:
                raise ValueError('CRS-NUMBER: complete exact custom-number lookup required')
            if number_matches:
                raise ValueError('CRS-NUMBER-COLLISION: requested number exists; never convert create into update')
            extended.metadata('learningItemNumber', parent['learningItemNumber'], fact['rest_attributes'].get('learningItemNumber', {}), 'POST')
        import course_field_update as fields
        from datetime import datetime, timezone
        from community_create_resolver import resolve_lookup
        root = resource(fact['describe'], ROOT)
        contract = checker_contract(request, fact)
        row = {'payload': parent}
        issues = fields.checker.check_submitted_fields(row, contract)
        if issues:
            raise ValueError('; '.join(issues))
        extended.validate_groups(parent)
        for key in parent.keys() & extended.FIELDS:
            extended.metadata(key, parent[key], fact['rest_attributes'].get(key, {}), 'POST')
        expected = fields.lookup_values({k: v for k, v in parent.items() if k not in FIELDS[:5]}, {}, root)
        for field, code in expected.items():
            obs = fact.get('lookups', {}).get(field, {})
            if obs.get('href') != fields.lookup_href(request, root, field):
                raise ValueError('CRS-LOOKUP: exact current field lookup required: ' + field)
            rows = fields.page_items(obs.get('pages'))
            exact = [r for r in rows if r.get('LookupCode') == code and r.get('LookupType') == fields.lookup_type(root, field)]
            if len(exact) != 1:
                raise ValueError('CRS-LOOKUP: missing or ambiguous code: ' + field)
            resolve_lookup(fields.page_items(obs.get('definitions')), expected=code, today=(now or datetime.now(timezone.utc)).date())
        refs = extended.references(parent)
        refs.update({k: [parent[k]] for k in extended.CODES & parent.keys() if k not in expected})
        extended.owner_checks(request, fact.get('owner_findings'), 'field_references', refs, now)
        extended.owner_checks(request, fact.get('owner_findings'), 'field_semantics', extended.semantics(parent), now)
        return {"status": "satisfied", "reason": "Complete exact-title lookup found no accessible Course; Fusion enforces uniqueness at creation", "matches": []}
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return {"status": "unverified", "reason": str(exc), "matches": []}


def checker_contract(request, fact):
    return {"businessObject": ROOT, "environment": request["environment"], "evidenceRef": SOURCE,
            "checkedAt": fact["checked_at"], "expiresAt": fact["expires_at"],
            "identityAttribute": "learningItemNumber", "operations": ["POST"],
            "attributes": fact["columns"], "restAttributes": fact["rest_attributes"]}


def verify_number_mapping(schema, describe):
    root = resource(describe, ROOT)
    finders = [f for f in root.get('collection', {}).get('finders', []) if f.get('name') == 'findByLearningItemNumber']
    keys = [a for a in schema.attributes[ROOT] if a.get('AttributeName') == 'learningItemNumber']
    if (len(finders) != 1 or len(keys) != 1 or keys[0].get('AttributeMapKeyReferenceType') != 'LOCAL'
            or keys[0].get('AttributeType') != 'ORA_SURROGATE_KEY'):
        raise ValueError('CRS-NUMBER: exact finder and registered LOCAL number mapping required')
