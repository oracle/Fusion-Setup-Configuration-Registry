"""Resolve existing Learning Path activities by title; never create catalog items.

Course identity uses the supplied owner query. Selector search uses the supplied
Learning Path finder plus VBCS's source-confirmed query field. All transport,
OAuth and origin checks stay in the core REST client.
"""
from copy import deepcopy
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from catalog_access import assess_access, validate_envelope
from learning_path_section_delete import all_items_operator
from community_create_resolver import REPO, VERSION, ResolutionError

PROVIDER = "learning-catalog.manage-learning-paths"
SOURCE = "learning_path_activity_resolver.collect_observation"
ENDPOINT = "/hcmRestApi/indexSearch/learningItemSearches"
COURSES = f"/hcmRestApi/resources/{VERSION}/learningCourses"
FINDER = "findItemsToAddToLearningPath"
TYPE_CODES = {"Course": "ORA_COURSE", "Self-Paced": "ORA_ELEARNING", "Event": "ORA_EVENT"}
TYPES = set(TYPE_CODES.values())
STATUSES = {"ORA_ACTIVE", "ORA_DRAFT"}
FIELDS = ("learningItemId", "learningItemNumber", "learningItemTitle",
          "learningItemType", "learningItemStatus")
DISPLAY_FIELDS = ["learningItemId", "learningItemNumber", "learningItemType",
    "learningItemTypeMeaning", "learningItemTypev2", "learningItemTitle",
    "learningItemTypeMeaningv2", "learningFormatMeaning", "eventTimezone",
    "offeringEventStartDate", "offeringEventEndDate", "eventTimezoneId",
    "liShortDescription", "learningItemStatus", "learningItemCoverArtLocation",
    "learningItemTrailerLocation"]
MAX_PAGES = 20
MAX_SECONDS = 30


def applies(request):
    return (request.get("task") == "manage-learning-paths"
            and (request.get("scope", {}).get("new_children") is True
                 or bool(request.get("inputs", {}).get("activities"))))


def intent(request):
    if request.get("operation") not in ("create", "create_section"):
        raise ValueError("This resolver supports new paths and new sections; other operations retain their current-graph contract")
    if request.get("operation") == "create_section":
        number = request.get("inputs", {}).get("learning_path", {}).get("learningItemNumber")
        if (request.get("execution_route") != "data_loader" or not isinstance(number, str)
                or not re.fullmatch(r"[A-Za-z0-9_.-]+", number) or request.get("object_key") != number):
            raise ValueError("New-section resolution requires one exact existing path number and the Data Loader route")
    rows = request.get("inputs", {}).get("activities")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Supply the existing learning-item activities")
    seen = set()
    for row in rows:
        if (not isinstance(row, dict) or not isinstance(row.get("row_id"), str)
                or not row["row_id"] or row["row_id"] in seen
                or row.get("type") not in TYPES
                or not isinstance(row.get("title"), str) or not row["title"].strip()
                or any(ord(c) < 32 for c in row["title"])):
            raise ValueError("Each activity requires a unique row ID, exact title and Course/Self-Paced/Event type")
        seen.add(row["row_id"])
    return rows


def search_request(title, offset=0):
    if not isinstance(title, str) or not title.strip() or type(offset) is not int or offset < 0:
        raise ValueError("Invalid selector title or offset")
    return {"securityFilters": {"type": "SPECIALIST"}, "finder": {"name": FINDER},
            "displayFields": DISPLAY_FIELDS.copy(), "filters": [
                {"name": "learningItemType", "terms": list(TYPE_CODES.values())},
                {"name": "learningItemStatus", "terms": ["ORA_ACTIVE", "ORA_DRAFT"]}],
            "offset": offset, "query": title}


def selection_type(row):
    """Event facet type is distinct from its eLearning storage type.

    Preserve both fields. Only the observed Event representation is aliased;
    Event definitions and arbitrary v2/base conflicts are not accepted.
    """
    base = row.get("learningItemType")
    v2 = row.get("learningItemTypev2")
    if v2 == "ORA_EVENT" and base in ("ORA_ELEARNING", "ORA_EVENT"):
        return "ORA_EVENT"
    if v2 is not None and v2 != base:
        raise ValueError("Selector base and facet learning-item types conflict")
    return base


def identity(row):
    if (not isinstance(row, dict) or isinstance(row.get("learningItemId"), bool)
            or not isinstance(row.get("learningItemId"), (int, str))
            or not re.fullmatch(r"[1-9][0-9]*", str(row["learningItemId"]))
            or not isinstance(row.get("learningItemNumber"), str) or not row["learningItemNumber"]
            or not isinstance(row.get("learningItemTitle"), str) or not row["learningItemTitle"]
            or row.get("learningItemType") not in TYPES
            or row.get("learningItemStatus") not in STATUSES):
        raise ValueError("Selector item identity, type or status is incomplete")
    selection_type(row)
    return {**{name: row[name] for name in FIELDS}, "learningItemId": int(row["learningItemId"]),
            **({"learningItemTypev2": row["learningItemTypev2"]} if row.get("learningItemTypev2") is not None else {})}


def validate_pages(pages):
    rows, seen_ids, seen_numbers = [], set(), set()
    offset, total, limit = 0, None, None
    if not isinstance(pages, list) or not 1 <= len(pages) <= MAX_PAGES:
        raise ValueError("Selector evidence is missing")
    for index, page in enumerate(pages):
        if (not isinstance(page, dict) or not isinstance(page.get("items"), list)
                or any(type(page.get(k)) is not int for k in ("offset", "count", "limit", "totalResults"))
                or type(page.get("hasMore")) is not bool or page["offset"] != offset
                or page["limit"] <= 0 or page["count"] != len(page["items"])
                or page["count"] > page["limit"] or page["totalResults"] < 0):
            raise ValueError("Selector paging metadata is malformed")
        if total is not None and (total != page["totalResults"] or limit != page["limit"]):
            raise ValueError("Selector paging changed during collection")
        total, limit = page["totalResults"], page["limit"]
        for item in page["items"]:
            item = identity(item)
            if item["learningItemId"] in seen_ids or item["learningItemNumber"] in seen_numbers:
                raise ValueError("Selector returned repeated or conflicting identities")
            seen_ids.add(item["learningItemId"]); seen_numbers.add(item["learningItemNumber"])
            rows.append(item)
        offset += page["count"]
        if (offset > total or page["hasMore"] != (offset < total)
                or page["hasMore"] and not page["count"]
                or index < len(pages) - 1 and not page["hasMore"]):
            raise ValueError("Selector paging is inconsistent")
    return rows, not pages[-1]["hasMore"] and offset == total


def selector_page(reads, body, timeout):
    # A narrow read-only POST, not a generic mutation adapter. No replay here.
    if getattr(reads, "session_failure", None):
        raise reads.session_failure
    reads.count += 1
    if reads.count > 100:
        raise ResolutionError("Read budget exhausted", "process timeout")
    with tempfile.TemporaryDirectory(prefix="learning-path-selector-") as tmp:
        body_file, response = Path(tmp)/"request.json", Path(tmp)/"response.json"
        body_file.write_text(json.dumps(body)); body_file.chmod(0o600)
        command = [sys.executable, str(REPO/"core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"),
            reads.host + ENDPOINT, "--method", "POST", "--body-file", str(body_file),
            "--header", "REST-Framework-Version=9", "--header", "Content-Type=application/json",
            "--properties", str(reads.properties), "--token-cache", str(reads.token_cache or "auto"),
            "--no-open-browser", "--callback-timeout", "1", "--timeout", str(max(1, int(timeout))),
            "--raw", "--output", str(response)]
        try:
            run = subprocess.run(command, cwd=REPO, capture_output=True, timeout=timeout + 1)
            if run.returncode or not response.is_file():
                raise ResolutionError("Learning Path selector read failed; retain core transport diagnostics", "Fusion API")
            return json.loads(response.read_text())
        except subprocess.TimeoutExpired:
            raise ResolutionError("Learning Path selector read timed out", "process timeout") from None
        except (OSError, UnicodeError, json.JSONDecodeError):
            raise ResolutionError("Learning Path selector returned unreadable evidence", "transport/environment") from None


def collect_observation(request, envelope, reads, *, clock=time.monotonic):
    fact = {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
            "provider": PROVIDER, "source": SOURCE, "candidates": []}
    try:
        rows = intent(request)
        if (assess_access(request, envelope).get("status") != "satisfied"
                and not (request.get("operation") == "create_section"
                         and all_items_operator(request, envelope))):
            raise ValueError("Verify signed-in Learning Paths operation access before resolving items")
        if any(request[k] != getattr(reads, k) for k in ("environment", "host", "runbook_ref")):
            raise ValueError("Activity reader differs from the selected target or Run Book")
    except ValueError as exc:
        fact["reason"] = str(exc); return fact
    for row in rows:
        observed = {"row_id": row["row_id"], "selector_request": search_request(row["title"]), "pages": []}
        fact["candidates"].append(observed)
        try:
            if row["type"] == "ORA_COURSE":
                title = row["title"]
                if any(c in title for c in "'\\"):
                    raise ValueError("Course query literal escaping is unverified; supply an exact identity")
                owner_rows = reads.pages(COURSES, {"q": "learningItemTitle='" + title + "'"})
                exact = [r for r in owner_rows if r.get("learningItemTitle") == title]
                if len(exact) != 1:
                    raise ValueError("Course title is absent or ambiguous in the complete owner response")
                observed["course_identity"] = identity(exact[0])
            started, offset = clock(), 0
            for _ in range(MAX_PAGES):
                remaining = MAX_SECONDS - (clock() - started)
                if remaining <= 0:
                    raise ValueError("Selector time budget exhausted; title resolution remains unverified")
                body = search_request(row["title"], offset)
                page = reads.learning_path_selector(body, remaining) if hasattr(reads, "learning_path_selector") else selector_page(reads, body, remaining)
                if not isinstance(page, dict) or not isinstance(page.get("items"), list):
                    raise ValueError("Malformed selector response")
                clean = {k: page.get(k) for k in ("offset", "count", "limit", "totalResults", "hasMore")}
                clean["items"] = [identity(item) for item in page["items"]]
                observed["pages"].append(clean)
                _, complete = validate_pages(observed["pages"])
                if complete:
                    break
                offset = clean["offset"] + clean["count"]
            if not complete:
                raise ValueError("Selector page budget exhausted; title resolution remains unverified")
        except (ValueError, ResolutionError) as exc:
            observed["reason"] = str(exc)
    return fact


def assess(request, fact, now=None):
    unknown = lambda reason: {"status": "unverified", "reason": reason, "resolved": []}
    try:
        rows = intent(request)
    except ValueError as exc:
        return {"status": "unsupported", "reason": str(exc), "resolved": []}
    if (not validate_envelope(request, fact, now) or fact.get("provider") != PROVIDER
            or fact.get("source") != SOURCE):
        return unknown("Collect current existing-item activity evidence for this request")
    candidates = fact.get("candidates")
    if not isinstance(candidates, list) or len(candidates) != len(rows):
        return unknown(fact.get("reason", "Incomplete activity evidence"))
    resolved, seen_ids = [], set()
    for row, observed in zip(rows, candidates):
        try:
            if observed.get("row_id") != row["row_id"] or observed.get("selector_request") != search_request(row["title"]):
                raise ValueError("Selector evidence differs from the spreadsheet activity")
            if observed.get("reason"):
                raise ValueError(observed["reason"])
            items, complete = validate_pages(observed.get("pages"))
            if not complete:
                raise ValueError("Incomplete title search cannot establish a unique selection")
            exact = [r for r in items if r["learningItemTitle"] == row["title"] and selection_type(r) == row["type"]]
            if len(exact) != 1:
                raise ValueError("Learning item title is absent or ambiguous among available candidates")
            item = exact[0]
            if row["type"] == "ORA_COURSE" and any(identity(observed.get("course_identity"))[k] != item[k] for k in FIELDS):
                raise ValueError("Course owner and selector identities disagree")
            if item["learningItemId"] in seen_ids:
                raise ValueError("The same learning item is already selected elsewhere in this path")
            seen_ids.add(item["learningItemId"])
            resolved.append({"row_id": row["row_id"], **item})
        except (ValueError, AttributeError, TypeError) as exc:
            return unknown(str(exc))
    return {"status": "satisfied", "reason": "Existing Course/Self-Paced/Event identities are available in the Learning Path selector", "resolved": resolved}
