"""Read-only exact-title discovery for an existing Learning Path.

Uses the core-backed FoundationReads adapter; never writes or approves a load.
The current title is separate from the requested replacement title.
"""
from copy import deepcopy
import re
import time
from urllib.parse import urlsplit

from catalog_access import assess_access, assess_scope, validate_envelope
from community_create_resolver import resource
import learning_path_duplicate_check as titles


def resolve(request, evidence, reads, describe, *, clock=time.monotonic):
    if request.get("task") != "manage-learning-paths" or request.get("operation") != "update":
        raise ValueError("Title identity discovery supports existing Learning Path updates only")
    value = request.get("inputs", {}).get("current_title")
    # Reuse the established literal restrictions without changing the request
    # or rebinding its access evidence to the replacement title.
    titles.title({"inputs": {"learning_path": {"learningItemTitle": value}}})
    if not validate_envelope(request, evidence):
        raise ValueError("Current request-bound identity/access evidence is required")
    access = assess_access(request, evidence)
    if (access.get("status") != "satisfied" or assess_scope(
            request, access, evidence.get("cap"), evidence.get("object_access")).get("status") != "satisfied"):
        raise ValueError("Verify Learning Paths operation access and object scope before discovery")
    if any(request[k] != getattr(reads, k) for k in ("environment", "host", "runbook_ref")):
        raise ValueError("Identity reader differs from the selected target or Run Book")
    titles.verify_describe(describe)
    finders = resource(describe, titles.ROOT).get("collection", {}).get("finders", [])
    exact = [f for f in finders if f.get("name") == "findByLearningItemNumber"]
    if len(exact) != 1 or not any(a.get("name") == "learningItemNumber" for a in exact[0].get("attributes", [])):
        raise ValueError("Describe must confirm the exact learningItemNumber finder")
    started, pages, offset = clock(), [], 0

    def get(path, query=None):
        if clock() - started >= titles.MAX_SECONDS:
            raise ValueError("Title identity lookup time budget exhausted")
        result = reads.get(path, query)
        if clock() - started >= titles.MAX_SECONDS:
            raise ValueError("Title identity lookup time budget exhausted")
        return result

    for _ in range(titles.MAX_PAGES):
        page = get(titles.ENDPOINT, titles.query(value, offset))
        pages.append(page)
        partial = deepcopy(pages)
        if page.get("hasMore") is not False:
            partial[-1]["hasMore"] = False
        titles.page_rows(partial, value)
        if page.get("hasMore") is False:
            break
        offset += page["count"]
    matches = titles.page_rows(pages, value)
    if len(matches) != 1:
        return {"status": "not_found" if not matches else "ambiguous", "matches": matches,
                "execution_approval_ready": False}
    candidate = matches[0]
    number = candidate["learningItemNumber"]
    # Finder separators/escaping must never be accepted from an untrusted row.
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", number):
        raise ValueError("Learning item number requires an unverified finder escaping contract")
    if request.get("object_key") not in (None, "", number, str(candidate["learningItemId"])):
        raise ValueError("Discovered identity conflicts with the requested object key")
    result = get(titles.ENDPOINT, {"finder": "findByLearningItemNumber;learningItemNumber=" + number,
                                 "limit": "2", "offset": "0"})
    if (result.get("hasMore") is not False or result.get("count") != 1
            or result.get("offset") != 0 or len(result.get("items", [])) != 1):
        raise ValueError("Exact-number finder did not return one complete match")
    item = result["items"][0]

    def same_identity(row):
        if (str(row.get("learningItemId")) != str(candidate["learningItemId"])
                or row.get("learningItemNumber") != number or row.get("learningItemTitle") != value):
            raise ValueError("Learning Path identity or title changed during resolution")

    same_identity(item)
    returned_links = item.get("links", []) + item.get("@context", {}).get("links", [])
    links = list(dict.fromkeys(link.get("href") for link in returned_links if link.get("rel") == "self"))
    if len(links) != 1 or not isinstance(links[0], str):
        raise ValueError("Exact-number result requires one returned item self link")
    parsed, host = urlsplit(links[0]), urlsplit(request["host"])
    if (parsed.scheme != "https" or parsed.hostname != host.hostname
            or (parsed.port or 443) != (host.port or 443) or parsed.username or parsed.password
            or parsed.query or parsed.fragment
            or not parsed.path.startswith(titles.ENDPOINT + "/")
            or "/" in parsed.path[len(titles.ENDPOINT) + 1:] or ".." in parsed.path):
        raise ValueError("Returned item self link is outside the selected resource/target")
    current = get(links[0])
    same_identity(current)
    return {"status": "resolved", "learningItemNumber": number,
            "learningItemId": candidate["learningItemId"], "self_link": links[0],
            "current": current, "matches": matches, "pages_checked": len(pages),
            "source": "learning_path_identity.resolve", "binding": deepcopy(evidence["binding"]),
            "checked_at": evidence["checked_at"], "expires_at": evidence["expires_at"],
            "execution_approval_ready": False}
