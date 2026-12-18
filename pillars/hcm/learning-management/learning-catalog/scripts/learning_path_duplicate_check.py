"""Read-only, request-bound exact-title collision gate for new Learning Paths."""
from copy import deepcopy
import time

from catalog_access import assess_access, validate_envelope, fingerprint
from community_create_resolver import VERSION, ResolutionError, resource

PROVIDER = "learning-catalog.manage-learning-paths"
SOURCE = "learning_path_duplicate_check.collect_observation"
ROOT = "learningPaths"
ENDPOINT = f"/hcmRestApi/resources/{VERSION}/{ROOT}"
FIELDS = ("learningItemId", "learningItemNumber", "learningItemTitle", "learningItemStatus")
MAX_PAGES = 20
MAX_SECONDS = 30


def applies(request):
    # Scope flags cannot opt a new creation out of duplicate checking.
    return request.get("task") == "manage-learning-paths" and request.get("operation") == "create"


def title(request):
    value = request.get("inputs", {}).get("learning_path", {}).get("learningItemTitle")
    if (not isinstance(value, str) or not value.strip() or len(value) > 250
            or any(ord(c) < 32 for c in value)):
        raise ValueError("Supply the new Learning Path title in inputs.learning_path.learningItemTitle")
    # Do not guess ADF query literal escaping. These titles need an owner-verified
    # escaping contract before this resolver can authorize creation.
    if any(c in value for c in "'\\"):
        raise ValueError("Learning Path title query escaping is unverified; resolve the query contract before submission")
    return value


def query(value, offset=0):
    return {"q": "learningItemTitle='" + value + "'", "fields": ",".join(FIELDS),
            "onlyData": "true", "limit": "100", "offset": str(offset)}


def verify_describe(describe):
    root = resource(describe, ROOT)
    attrs = [a for a in root.get("attributes", []) if a.get("name") == "learningItemTitle"]
    if (len(attrs) != 1 or attrs[0].get("queryable") is not True
            or not any(a.get("method") == "GET" for a in root.get("collection", {}).get("actions", []))):
        raise ValueError("Current target Describe must advertise queryable learningItemTitle and collection GET")


def page_rows(pages, value):
    rows, offset, seen = [], 0, set()
    if not isinstance(pages, list) or not 1 <= len(pages) <= MAX_PAGES:
        raise ValueError("Missing complete duplicate-title search evidence")
    for index, page in enumerate(pages):
        if (not isinstance(page, dict) or not isinstance(page.get("items"), list)
                or type(page.get("hasMore")) is not bool or type(page.get("offset")) is not int
                or page["offset"] != offset or type(page.get("count")) is not int
                or page["count"] != len(page["items"]) or not 0 <= page["count"] <= 100
                or type(page.get("limit")) is not int or page["limit"] != 100
                or page["hasMore"] and not page["count"]
                or index < len(pages)-1 and not page["hasMore"]):
            raise ValueError("Duplicate-title paging is incomplete or inconsistent")
        for item in page["items"]:
            if (not isinstance(item, dict) or item.get("learningItemTitle") != value
                    or isinstance(item.get("learningItemId"), bool)
                    or not str(item.get("learningItemId", "")).isdigit()
                    or int(item["learningItemId"]) <= 0
                    or any(not isinstance(item.get(k), str) or not item[k]
                           for k in ("learningItemNumber", "learningItemStatus"))):
                raise ValueError("Duplicate-title response contains a non-exact title or incomplete identity")
            keys = (str(item["learningItemId"]), item["learningItemNumber"])
            if any(k in seen for k in keys):
                raise ValueError("Duplicate-title response repeats an identity")
            seen.update(keys)
            rows.append({k: item[k] for k in FIELDS})
        offset += page["count"]
    if pages[-1]["hasMore"]:
        raise ValueError("Duplicate-title search was not completed; do not infer absence")
    return rows


def collect_observation(request, envelope, reads, describe, *, clock=time.monotonic):
    fact = {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
            "provider": PROVIDER, "source": SOURCE, "pages": [], "describe": describe}
    try:
        value = title(request)
        verify_describe(describe)
        if assess_access(request, envelope).get("status") != "satisfied":
            raise ValueError("Verify signed-in Learning Paths operation access before duplicate lookup")
        if any(request[k] != getattr(reads, k) for k in ("environment", "host", "runbook_ref")):
            raise ValueError("Duplicate reader differs from the selected target or Run Book")
        fact["query"] = query(value)
        started, offset = clock(), 0
        for _ in range(MAX_PAGES):
            if clock() - started >= MAX_SECONDS:
                raise ValueError("Duplicate-title time budget exhausted")
            page = reads.get(ENDPOINT, query(value, offset))
            if clock() - started >= MAX_SECONDS:
                raise ValueError("Duplicate-title time budget exhausted")
            fact["pages"].append({k: deepcopy(page.get(k)) for k in ("items", "offset", "count", "limit", "hasMore")})
            if page.get("hasMore") is False:
                page_rows(fact["pages"], value)
                break
            # Validate each intermediate page without treating it as complete.
            partial = deepcopy(fact["pages"])
            partial[-1]["hasMore"] = False
            page_rows(partial, value)
            offset += page["count"]
        page_rows(fact["pages"], value)
    except (ValueError, ResolutionError, TypeError, AttributeError, KeyError) as exc:
        fact["reason"] = str(exc)
    return fact


def assess(request, fact, now=None):
    def answer(status, reason, matches=None):
        return {"status": status, "reason": reason, "matches": matches or []}
    try:
        value = title(request)
        if (not validate_envelope(request, fact, now) or fact.get("provider") != PROVIDER
                or fact.get("source") != SOURCE):
            raise ValueError("Collect fresh duplicate-title evidence bound to this target, principal, title and artifact")
        if fact.get("reason"):
            raise ValueError(fact["reason"])
        verify_describe(fact.get("describe"))
        if fact.get("query") != query(value):
            raise ValueError("Duplicate-title query differs from the retained creation title")
        matches = page_rows(fact.get("pages"), value)
        if not matches:
            return answer("satisfied", "No accessible exact-title Learning Path found in the complete current-target search")
        expected = {"action": "create_another", "title": value,
                    "existing_learning_item_numbers": sorted(r["learningItemNumber"] for r in matches)}
        if request.get("inputs", {}).get("duplicate_title_decision") == expected:
            return answer("satisfied", "Retain the explicit decision to create another path with this title and these matches in final approval", matches)
        return answer("missing", "Existing Learning Path title found: present matches; choose a different title or explicitly approve creating another with the same title. Do not reuse or update it automatically", matches)
    except (ValueError, ResolutionError, TypeError, AttributeError, KeyError) as exc:
        return answer("unverified", str(exc))



def validate_records(request, fact, captured_records, now=None):
    """Check the live loader capture; never read source files or create payloads.

    The trusted host supplies records from the same awaiting_task_rules event
    and retains that session through approval. A digest binds provider evidence
    to the capture; it is not an authorization or a recoverable preview.
    """
    try:
        decision = assess(request, fact, now)
        if decision["status"] != "satisfied":
            return [decision["reason"]]
        if (not isinstance(captured_records, list) or not captured_records
                or request.get("capture_fingerprint") != fingerprint(captured_records)):
            return ["Validate the same live Data Loader captured records bound to this request"]
        roots = captured_roots(captured_records)
        group_key = request.get("inputs", {}).get("learning_path", {}).get("PathImportKey")
        if group_key is not None:
            if not isinstance(group_key, str) or not group_key.strip():
                raise ValueError("Invalid selected group key")
            roots = [r for r in roots if r.get("PathImportKey") == group_key]
        if (len(roots) != 1 or roots[0].get("learningItemTitle") != title(request)
                or roots[0].get("RestAction") != "POST"):
            return ["Captured rows must create exactly the selected Learning Path title checked for duplicates; select PathImportKey for a multi-path load"]
        return []
    except (ValueError, ResolutionError, TypeError, KeyError):
        return ["Live captured records could not establish the checked Learning Path creation title"]


def captured_roots(captured_records):
    """Extract root rows from the core capture after strict shape checks."""
    roots = []
    for source in captured_records:
        if (not isinstance(source, dict) or not isinstance(source.get("source"), str)
                or not source["source"] or not isinstance(source.get("sections"), list)):
            raise ValueError("Invalid captured source")
        seen = set()
        for section in source["sections"]:
            if not isinstance(section, dict):
                raise ValueError("Invalid captured section")
            discriminator = section.get("discriminator")
            headers, rows = section.get("headers"), section.get("rows")
            if (not isinstance(discriminator, str) or not discriminator or discriminator in seen
                    or not isinstance(headers, list) or not headers
                    or any(not isinstance(h, str) or not h for h in headers)
                    or len(set(headers)) != len(headers) or not isinstance(rows, list)):
                raise ValueError("Invalid captured section shape")
            seen.add(discriminator)
            for row in rows:
                if (not isinstance(row, list) or len(row) != len(headers)
                        or any(not isinstance(v, (str, int, float, bool, type(None))) for v in row)):
                    raise ValueError("Invalid captured row shape")
                if discriminator == ROOT:
                    roots.append(dict(zip(headers, row)))
    return roots
