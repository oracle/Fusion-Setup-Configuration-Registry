"""Request-bound SPL/Event selection for Courses; never association authorization.

The fixed POST is an index search, not a create operation. Fusion still owns
association-time enforcement. See manage-courses/references/spl-eligibility.md.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

from copy import deepcopy
import json
import re
import socket
from urllib.parse import urlsplit

from catalog_access import assess_access, binding, validate_envelope
from community_create_resolver import REPO, VERSION, ResolutionError, module

PROVIDER = "learning-catalog.manage-courses"
SOURCE = "course_child_eligibility.collect_observation"
ENDPOINT = "/hcmRestApi/indexSearch/learningItemSearches"
FINDER = "findItemsToAddToCourse"
COURSES = f"/hcmRestApi/resources/{VERSION}/learningCourses"
SPL = f"/hcmRestApi/resources/{VERSION}/learningSelfPacedItems"
EVENTS = f"/hcmRestApi/resources/{VERSION}/learningEvents"
OWNERS = {"self_paced": (SPL, "manage-self-paced-learning"), "event": (EVENTS, "manage-events")}
PAGE_SIZE = 25
MAX_PAGES = 20
OTHER_INTENT = {"children", "child", "offerings", "offering_and_relationship_plan"}
IDENTITY_FIELDS = ("learningItemId", "learningItemNumber", "learningItemType", "learningItemStatus")
EVENT_TYPES = frozenset({"ORA_IN_PERSON", "ORA_WEBINAR"})
ASSOCIATION_STATUSES = frozenset({"ORA_DRAFT", "ORA_ACTIVE"})


def applies(request):
    if request.get("task") != "manage-courses":
        return False
    inputs = request.get("inputs", {})
    return (request.get("scope", {}).get("new_children") is True
            or isinstance(inputs, dict) and bool(({"activities"} | OTHER_INTENT).intersection(inputs))
            or bool(OTHER_INTENT.intersection(request)))


def association_requested(request):
    """Retain-only intent still needs membership validation, but adds no rows."""
    if not applies(request):
        return False
    inputs = request.get("inputs", {})
    rows = inputs.get("activities") if isinstance(inputs, dict) else None
    return (request.get("scope", {}).get("new_children") is True
            or bool(OTHER_INTENT.intersection(request))
            or not isinstance(inputs, dict) or bool(OTHER_INTENT.intersection(inputs))
            or not isinstance(rows, list) or not rows
            or any(not isinstance(r, dict) or r.get("intent") != "retain" for r in rows))


def number(value):
    # Finder delimiters must never turn a number into another finder parameter.
    if (not isinstance(value, str) or not value.strip() or value != value.strip()
            or any(ord(c) < 32 or c in ";,=|" for c in value)):
        raise ValueError("An exact nonblank learning-item number without finder delimiters is required")
    return value


def item_id(value):
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not re.fullmatch(r"[1-9][0-9]*", str(value)):
        raise ValueError("Exact learning-item ID is unavailable")
    return str(value)


def intent(request):
    inputs = request.get("inputs", {})
    if (request.get("task") != "manage-courses" or request.get("operation") not in ("create", "update")
            or not isinstance(inputs, dict) or OTHER_INTENT.intersection(inputs)
            or OTHER_INTENT.intersection(request)):
        raise ValueError("LC-CHILD: only explicit existing SPL/Event add/retain intent is supported")
    rows = inputs.get("activities")
    if not isinstance(rows, list) or not rows:
        raise ValueError("LC-CHILD: supply an explicit nonempty activities list; other child operations remain unsupported")
    supplied = [number(v) for v in (request.get("object_key"), inputs.get("learningItemNumber")) if v is not None and v != ""]
    if len(set(supplied)) > 1:
        raise ValueError("Conflicting target Course numbers")
    if request["operation"] == "update" and not supplied:
        raise ValueError("An exact existing Course number is required")
    if not supplied and (not isinstance(request.get("row_id"), str) or not request["row_id"].strip()):
        raise ValueError("A numberless new Course requires its selected row_id")
    target = {"operation": request["operation"], "number": supplied[0] if supplied else None,
              "row_id": request.get("row_id")}
    return target, rows


def row_error(row):
    if (not isinstance(row, dict) or set(row) != {"activityNumber", "kind", "intent"}
            or not isinstance(row.get("kind"), str) or row.get("kind") not in OWNERS
            or row.get("intent") not in ("add", "retain")):
        return "LC-CHILD: only existing self_paced/event activities with add/retain intent are supported"
    try:
        number(row["activityNumber"])
    except ValueError as exc:
        return str(exc)
    return None


def search_request(candidate, offset=0):
    number(candidate)
    if type(offset) is not int or offset < 0 or offset >= PAGE_SIZE * MAX_PAGES or offset % PAGE_SIZE:
        raise ValueError("Invalid bounded selector offset")
    return {"finder": {"name": FINDER}, "securityFilters": {"type": "SPECIALIST"},
            "query": candidate, "searchFields": ["learningItemNumber"],
            "displayFields": ["learningItemId", "learningItemNumber"],
            "limit": PAGE_SIZE, "offset": offset}


def search_page(reads, candidate, offset=0):
    """One fixed search via core transport, current session only, no temp files.

    Share the Course reader's target, lock, session-failure state and total
    request budget. Do not expose a generic POST method on SharedReads.
    """
    payload = search_request(candidate, offset)
    with reads.read_lock:
        if reads.session_failure:
            raise reads.session_failure
        auth = module("course_selector_auth", "core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
        core = module("course_selector_rest", "core/fusion-api/rest-api-client/scripts/rest_client_common.py")
        properties = getattr(reads, "properties", None) or REPO / "core/auth/fusionEnv.properties"
        props = learning_security.checked_properties(auth.read_properties(properties))
        if props.get("restBaseUrl", "").rstrip("/") != reads.host or props.get("environment") != reads.environment:
            raise ResolutionError("Selector target differs from the active Course reader")
        origin = urlsplit(reads.host)
        if origin.port == 0 or origin.path or origin.query or origin.fragment:
            raise ResolutionError("Selector requires the selected Fusion HTTPS origin")
        transport_props = {"restBaseUrl": reads.host}
        url = reads.host + ENDPOINT
        auth.require_authorized_rest_url(transport_props, url)
        # Core owns enrolled endpoint derivation and resolves the "auto" cache
        # sentinel. Passing that sentinel to the file reader bypasses resolution.
        props = {**props, **auth.oauth_endpoints(props)}
        token_cache = getattr(reads, "token_cache", None)
        cache_path = auth.token_cache_path(props, str(token_cache) if token_cache else None)
        token = auth.load_file_cached_access_token(cache_path, props)
        if not token:
            reads.session_failure = ResolutionError("Existing session unavailable; resume core authentication", "auth/authz")
            raise reads.session_failure
        reads.count += 1
        if reads.count > 100:
            raise ResolutionError("Read budget exhausted; selector remains incomplete")
        try:
            raw, _, status = core.request_bytes(transport_props, url, method="POST", access_token=token,
                headers={"Accept": "application/json", "Content-Type": "application/json"},
                json_body=payload, timeout=25)
            if status != 200:
                raise ResolutionError("Selector did not return HTTP 200", "Fusion API")
            return json.loads(raw)
        except core.FusionHttpError as exc:
            failure = ResolutionError("Selector HTTP " + str(exc.status_code),
                "auth/authz" if exc.status_code in (401, 403) else "Fusion API")
            if exc.status_code in (401, 403):
                reads.session_failure = failure
            raise failure from None
        except (TimeoutError, socket.timeout):
            raise ResolutionError("Selector request timed out", "process timeout") from None
        except (UnicodeError, json.JSONDecodeError):
            raise ResolutionError("Selector returned invalid JSON", "Fusion API") from None
        except RuntimeError:
            raise ResolutionError("Selector transport unavailable", "transport/environment") from None


def validate_pages(candidate, pages, *, complete=True):
    """Validate complete index pagination and exact identity, not fuzzy matches."""
    if not isinstance(pages, list) or not 1 <= len(pages) <= MAX_PAGES:
        raise ValueError("Complete selector pages are required")
    rows, seen_ids, seen_numbers, total = [], set(), set(), None
    for index, page in enumerate(pages):
        if not isinstance(page, dict):
            raise ValueError("Malformed selector page")
        batch = page.get("items")
        if (not isinstance(batch, list) or any(not isinstance(x, dict) for x in batch)
                or type(page.get("hasMore")) is not bool
                or any(type(page.get(k)) is not int for k in ("offset", "limit", "count", "totalResults"))
                or page["offset"] != index * PAGE_SIZE or page["limit"] != PAGE_SIZE
                or page["count"] != len(batch) or len(batch) > PAGE_SIZE or page["totalResults"] < 0):
            raise ValueError("Selector pagination is malformed or incomplete")
        if total is not None and total != page["totalResults"]:
            raise ValueError("Selector total changed during pagination")
        total = page["totalResults"]
        for row in batch:
            key = (number(row.get("learningItemNumber")), item_id(row.get("learningItemId")))
            if key[0] in seen_numbers or key[1] in seen_ids:
                raise ValueError("Repeated selector identity")
            seen_numbers.add(key[0])
            seen_ids.add(key[1])
        rows.extend(batch)
        if (page["hasMore"] != (len(rows) < total) or len(rows) > total
                or page["hasMore"] and len(batch) != PAGE_SIZE
                or index < len(pages) - 1 and not page["hasMore"]):
            raise ValueError("Selector pagination is inconsistent")
    if complete and (pages[-1]["hasMore"] or len(rows) != total):
        raise ValueError("Selector pagination is incomplete")
    exact = [row for row in rows if row["learningItemNumber"] == candidate]
    if len(exact) > 1:
        raise ValueError("Ambiguous selector identity")
    return exact


def selection(reads, candidate, observation):
    observation.update(endpoint=ENDPOINT, request=search_request(candidate), pages=[], complete=False)
    pages = observation["pages"]
    for offset in range(0, PAGE_SIZE * MAX_PAGES, PAGE_SIZE):
        page = search_page(reads, candidate, offset)
        if not isinstance(page, dict) or not isinstance(page.get("items"), list):
            raise ValueError("Malformed selector response")
        # Persist only identity and paging evidence, not catalog descriptions.
        clean = {k: page.get(k) for k in ("offset", "limit", "count", "hasMore", "totalResults")}
        clean["items"] = [{k: row.get(k) for k in ("learningItemId", "learningItemNumber")}
                          if isinstance(row, dict) else row for row in page["items"]]
        pages.append(clean)
        # Reject malformed, changing or repeated pages before another request.
        validate_pages(candidate, pages, complete=False)
        if page.get("hasMore") is False:
            validate_pages(candidate, pages)
            observation["complete"] = True
            return
    raise ValueError("Selector page budget exhausted")


def link(item, rel, root, name=None):
    links = item.get("links", []) + item.get("@context", {}).get("links", [])
    found = {r.get("href") for r in links if isinstance(r, dict) and r.get("rel") == rel
             and (name is None or r.get("name") == name)}
    if len(found) != 1 or not isinstance(next(iter(found)), str):
        raise ValueError("One returned item/child link is required")
    href = next(iter(found))
    path = urlsplit(href).path
    if not path.startswith(root + "/") or (rel == "self" and "/child/" in path):
        raise ValueError("Returned link leaves the selected owner resource")
    return href


def resolve(reads, root, candidate):
    found = reads.pages(root, {"finder": "findByLearningItemNumber;learningItemNumber=" + number(candidate)})
    exact = [r for r in found if r.get("learningItemNumber") == candidate]
    if len(exact) != 1:
        raise ValueError("Exactly one owner-resource identity is required")
    item = reads.get(link(exact[0], "self", root))
    if (item.get("learningItemNumber") != candidate
            or item_id(item.get("learningItemId")) != item_id(exact[0].get("learningItemId"))):
        raise ValueError("Owner item identity changed")
    return item


def identity(item, *, for_add=True, kind="self_paced"):
    result = {k: item.get(k) for k in IDENTITY_FIELDS}
    number(result["learningItemNumber"])
    result["learningItemId"] = item_id(result["learningItemId"])
    if not isinstance(result["learningItemType"], str) or not result["learningItemType"]:
        raise ValueError("Owner item type is unavailable")
    if kind not in OWNERS or (kind == "event" and result["learningItemType"] not in EVENT_TYPES) or (
            kind == "self_paced" and result["learningItemType"] in EVENT_TYPES | {"ORA_EVENT", "ORA_COURSE", "ORA_CLASS", "ORA_SPECIALIZATION"}):
        raise ValueError("Owner response does not match the selected activity kind")
    if not isinstance(result["learningItemStatus"], str) or not result["learningItemStatus"]:
        raise ValueError("Owner status is unavailable")
    if for_add and result["learningItemStatus"] not in ASSOCIATION_STATUSES:
        raise ValueError("Owner status must be observed as Draft or Active")
    return result


def validate_membership_identity(member, owner, kind):
    """Course Event membership exposes a category; the owner exposes its subtype."""
    resolved = identity(owner, for_add=False, kind=kind)
    member_type = "ORA_EVENT" if kind == "event" else resolved["learningItemType"]
    if (number(member.get("activityNumber")) != resolved["learningItemNumber"]
            or item_id(member.get("learningItemId")) != resolved["learningItemId"]
            or member.get("learningItemType") != member_type):
        raise ValueError("Course membership and owner identity differ")


def validate_session_membership_identity(member, owner, kind):
    """Session readback also accepts the deployed SPL category/format shape.

    Keep the legacy helper unchanged. A category alone never establishes the
    subtype: current membership must expose its exact owner format and status.
    """
    resolved = identity(owner, for_add=False, kind=kind)
    if ('learningItemNumber' in member
            and member['learningItemNumber'] != resolved['learningItemNumber']):
        raise ValueError("Course membership number differs from its owner")
    if (kind == "self_paced" and member.get("learningItemType") == "ORA_SELF_PACED"
            and resolved["learningItemType"] != "ORA_SELF_PACED"):
        if (member.get("learningItemFormat") != resolved["learningItemType"]
                or member.get("learningItemStatus") != resolved["learningItemStatus"]
                or ("activityStatus" in member and member["activityStatus"] != resolved["learningItemStatus"])):
            raise ValueError("Course SPL membership format or status differs from its owner")
        member = {**member, "learningItemType": resolved["learningItemType"]}
    validate_membership_identity(member, resolved, kind)


def decision(row, observation, membership, operation):
    selected = identity(observation["identity"], for_add=row["intent"] == "add", kind=row["kind"])
    if observation.get("resource") != OWNERS[row["kind"]][0] or selected["learningItemNumber"] != row["activityNumber"]:
        raise ValueError("Candidate does not match its owner-resource evidence")
    if operation == "update":
        if not isinstance(membership, dict) or membership.get("complete") is not True:
            raise ValueError("Complete current Course membership is required")
        present = row["activityNumber"] in membership["activityNumbers"]
    else:
        present = False
    if row["intent"] == "retain":
        if not present:
            raise ValueError("Retained activity is not established in the target Course")
        return "not_applicable", "Existing Course membership verified; no new addition"
    if present:
        return "missing", "Activity is already under the target Course; use retain intent"
    search = observation["selection"]
    if (search.get("endpoint") != ENDPOINT or search.get("request") != search_request(row["activityNumber"])
            or search.get("complete") is not True):
        raise ValueError("Selector request differs from the fixed Course selection contract")
    matches = validate_pages(row["activityNumber"], search.get("pages"))
    if not matches:
        return "missing", "Selection eligibility not established; exclusion reason is unknown"
    if item_id(matches[0]["learningItemId"]) != selected["learningItemId"]:
        raise ValueError("Selector and owner IDs differ")
    return "satisfied", "Exact owner identity returned by the Course selector"


def access(request, envelope, kind="self_paced"):
    if kind not in OWNERS:
        raise ValueError("Unsupported activity owner")
    if assess_access(request, envelope).get("status") != "satisfied":
        raise ValueError("Course operation access is unverified")
    if request.get("operation") == "create" and "CourseImportKey" in request.get("inputs", {}):
        association_request = {**request, "operation": "update"}
        association_evidence = {**envelope, "binding": binding(association_request)}
        if assess_access(association_request, association_evidence).get("status") != "satisfied":
            raise ValueError("Course association access is independently required")
    owner_request = {**request, "task": OWNERS[kind][1], "operation": "read"}
    owner_evidence = {**envelope, "binding": binding(owner_request)}
    if assess_access(owner_request, owner_evidence).get("status") != "satisfied":
        raise ValueError("Activity owner read access is unverified; Course access is not sufficient")


def collect_observation(request, envelope, reads):
    fact = {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
            "provider": PROVIDER, "source": SOURCE, "candidates": []}
    try:
        target, rows = intent(request)
        fact["target_course"] = target
        fact["candidates"] = [{"intent": deepcopy(row)} for row in rows]
        if assess_access(request, envelope).get("status") != "satisfied":
            raise ValueError("Course operation access is unverified")
        # Check each supported owner before any transport; failures remain per candidate.
        owner_errors = {}
        for kind in {r.get("kind") for r in rows if isinstance(r, dict) and isinstance(r.get("kind"), str)} & OWNERS.keys():
            try:
                access(request, envelope, kind)
            except ValueError:
                owner_errors[kind] = "Activity owner read access is unverified"
        if any(request[k] != getattr(reads, k) for k in ("environment", "host", "runbook_ref")):
            raise ValueError("Eligibility reader differs from the request target")
        membership = None
        if request["operation"] == "update":
            course = resolve(reads, COURSES, target["number"])
            child_link = link(course, "child", COURSES, "activities")
            if urlsplit(child_link).path != urlsplit(link(course, "self", COURSES)).path + "/child/activities":
                raise ValueError("Membership link differs from the resolved Course")
            activities = reads.pages(child_link)
            numbers = [number(r.get("activityNumber")) for r in activities]
            if len(numbers) != len(set(numbers)):
                raise ValueError("Ambiguous current membership")
            membership = {"complete": True, "learningItemNumber": target["number"],
                          "learningItemId": item_id(course.get("learningItemId")), "activityNumbers": numbers,
                          "learningItemStatus": course.get("learningItemStatus"),
                          'activities': [{k: r[k] for k in ('activityNumber', 'learningItemId', 'learningItemType', 'learningItemFormat', 'learningItemStatus') if k in r} for r in activities]}
            membership['catalog_context'] = {k: deepcopy(course[k]) for k in (
                *IDENTITY_FIELDS, 'learningItemVisibility', 'learningItemCatalogProfileNumber') if k in course}
            if course.get('learningItemStatus') == 'ORA_ACTIVE':
                import course_field_update as fields
                membership['course'] = {k: course[k] for k in IDENTITY_FIELDS if k in course}
                membership['collections'] = {'activities': fields.pages(reads, child_link)}
                if [number(r.get('activityNumber')) for r in fields.page_items(membership['collections']['activities'])] != numbers:
                    raise ValueError('Membership changed while reading impact')
                for name in ('metrics', 'whereUsed', 'changeRequests'):
                    keys = ('learningItemId', *fields.METRICS) if name == 'metrics' else None
                    membership['collections'][name] = fields.pages(reads, fields.child_href(course, name), keys)
                membership['owner_findings'] = {k: deepcopy(v) for k, v in envelope.get('foundations', {}).items() if k == 'field_impact'}
        fact["membership"] = membership
    except (ValueError, KeyError, TypeError, AttributeError):
        # Input/capability details are recomputed by assess; never expose transport bodies.
        fact["collection_failure"] = "Access, target or current membership could not be established"
        return fact
    seen = set()
    for row, observed in zip(rows, fact["candidates"]):
        error = row_error(row)
        if error:
            observed["collection_failure"] = error
            continue
        candidate = row["activityNumber"]
        if candidate in seen:
            observed["collection_failure"] = "Duplicate requested activity"
            continue
        seen.add(candidate)
        try:
            if row["kind"] in owner_errors:
                raise ValueError(owner_errors[row["kind"]])
            root = OWNERS[row["kind"]][0]
            observed["resource"] = root
            owner = resolve(reads, root, candidate)
            observed["identity"] = identity(owner, for_add=row["intent"] == "add", kind=row["kind"])
            parent_fields = ("learningItemParentId", "learningItemParentNumber")
            observed["parent_observed"] = all(k in owner for k in parent_fields)
            observed["parent"] = {k: owner.get(k) for k in parent_fields}
            if (row['kind'] == 'self_paced' and row['intent'] == 'add'
                    and membership and membership.get('learningItemStatus') == 'ORA_ACTIVE'
                    and 'field_impact' not in membership.get('owner_findings', {})
                    and not fields.page_items(membership['collections']['whereUsed'])
                    and any(fields.checker.integer_value(m.get(k)) for m in fields.page_items(membership['collections']['metrics'])
                            for k in fields.METRICS)):
                import self_paced_state as spl
                observed['impact_collections'] = {name: spl.pages(reads, spl.returned(reads, owner, 'child', name))
                    for name in ('metrics', 'whereUsed', 'changeRequests')}
            if row["intent"] == "add" and (membership is None or candidate not in membership["activityNumbers"]):
                observed["selection"] = {}
                selection(reads, candidate, observed["selection"])
            decision(row, observed, membership, request["operation"])
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            observed["collection_failure"] = "Candidate identity or selector evidence is incomplete"
            observed["failure_class"] = getattr(exc, "failure_class", "input_validation")
    return fact


def assess(request, fact, now=None):
    def result(status, reason, candidates=None):
        return {"status": status, "reason": reason, "candidates": candidates or []}
    try:
        target, rows = intent(request)
    except ValueError as exc:
        return result("unsupported", str(exc))
    def unknown(reason):
        return result("unverified", reason, [{"intent": deepcopy(row),
            "status": "unsupported" if row_error(row) else "unverified",
            "reason": row_error(row) or reason} for row in rows])
    if (not validate_envelope(request, fact, now) or fact.get("provider") != PROVIDER
            or fact.get("source") != SOURCE or fact.get("target_course") != target
            or fact.get("collection_failure")):
        return unknown("Collect fresh access, target and membership evidence through the Course activity resolver")
    observations = fact.get("candidates")
    if not isinstance(observations, list) or len(observations) != len(rows):
        return unknown("Evidence must retain every requested activity")
    results, seen = [], set()
    for row, observed in zip(rows, observations):
        status, reason = "unverified", "Candidate evidence is incomplete or differs from intent"
        error = row_error(row)
        if error:
            status, reason = "unsupported", error
        elif row["activityNumber"] in seen:
            status, reason = "unverified", "Duplicate requested activity"
        elif isinstance(observed, dict) and observed.get("intent") == row and not observed.get("collection_failure"):
            try:
                membership = fact.get("membership")
                if request["operation"] == "update":
                    if (not isinstance(membership, dict) or membership.get("learningItemNumber") != target["number"]
                            or not isinstance(membership.get("activityNumbers"), list)
                            or len(membership["activityNumbers"]) != len(set(membership["activityNumbers"]))):
                        raise ValueError("Membership evidence differs from the target Course")
                    item_id(membership.get("learningItemId"))
                    for value in membership["activityNumbers"]:
                        number(value)
                status, reason = decision(row, observed, membership, request["operation"])
            except (ValueError, KeyError, TypeError, AttributeError):
                pass
        if isinstance(row, dict) and isinstance(row.get("activityNumber"), str):
            seen.add(row["activityNumber"])
        results.append({"intent": deepcopy(row), "status": status, "reason": reason})
    states = {r["status"] for r in results}
    status = next((s for s in ("unsupported", "unverified", "missing") if s in states),
                  "satisfied" if "satisfied" in states else "not_applicable")
    return result(status, "Activity selection only; association execution has a separate gate", results)
