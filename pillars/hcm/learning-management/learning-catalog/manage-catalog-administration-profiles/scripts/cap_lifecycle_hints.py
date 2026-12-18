"""Exact-parent CAP action-hint observation; never grants or provider absence.

The source view has cardinality one. A partial or multi-row response cannot
establish eligibility, even when its first row contains CAN_DEACTIVATE.
"""
from __future__ import annotations

import re
from urllib.parse import quote, unquote, urlsplit

import cap_read
import cap_lifecycle_policy as policy
from cap_profile_inspection import child_names

RESOURCE = "userActionHints"
FIELD = "canManageLearningItem"


def observe(fetch, root, *, parent_path, host, baseline, observed_at):
    result = {"status": "unavailable", "complete": False, "can_deactivate": None, "can_delete": None,
              "observed_at": observed_at, "baseline_sha256": policy.digest(baseline),
              "grants_verified": False, "provider_absence_verified": False}
    try:
        policy.require(RESOURCE in child_names(root), "Action-hint child is not advertised", "catalog mismatch")
        if isinstance(root.get("children"), list):
            policy.require(sum(isinstance(c, dict) and c.get("name") == RESOURCE for c in root["children"]) == 1,
                           "Ambiguous action-hint advertisement", "catalog mismatch")
        path = parent_path + "/child/" + RESOURCE
        description = cap_read.resource_description(fetch(path + "/describe", {}), RESOURCE)
        attrs = description.get("attributes")
        policy.require(isinstance(attrs, list) and all(isinstance(a, dict) and isinstance(a.get("name"), str) for a in attrs)
                       and len({a["name"] for a in attrs}) == len(attrs), "Invalid action-hint metadata", "catalog mismatch")
        field = next((a for a in attrs if a["name"] == FIELD), {})
        collection = description.get("collection")
        actions = collection.get("actions") if isinstance(collection, dict) else None
        policy.require(field.get("type") == "string" and field.get("updatable") is False
                       and isinstance(actions, list)
                       and any(isinstance(a, dict) and a.get("method") == "GET" for a in actions),
                       "Read-only action-hint contract is unavailable", "catalog mismatch")
        # Two rows expose a cardinality violation without relying on hidden IDs
        # or accepting an arbitrary first row. hasMore must explicitly be false.
        page = fetch(path, {"onlyData": "false", "fields": FIELD, "limit": "2", "offset": "0"})
        policy.require(isinstance(page, dict) and isinstance(page.get("items"), list),
                       "Invalid action-hint collection", "catalog mismatch")
        count, offset, limit = page.get("count"), page.get("offset"), page.get("limit")
        policy.require(type(count) is int and count == len(page["items"]) and count == 1
                       and type(offset) is int and offset == 0 and type(limit) is int and 1 <= limit <= 2
                       and page.get("hasMore") is False,
                       "Action hints must contain exactly one complete row", "catalog mismatch")
        row = page["items"][0]
        policy.require(isinstance(row, dict) and FIELD in row, "Action-hint value is missing", "catalog mismatch")
        context = row.get("@context")
        policy.require(isinstance(context, dict) and isinstance(context.get("key"), str)
                       and 0 < len(context["key"]) <= 2000, "Action-hint identity is missing", "catalog mismatch")
        key = unquote(context["key"])
        policy.require(key not in {".", ".."} and not any(c in key for c in "/\\?#")
                       and all(ord(c) >= 32 and ord(c) != 127 for c in key),
                       "Unsafe action-hint identity", "catalog mismatch")
        links = context.get("links")
        policy.require(isinstance(links, list) and len(links) <= 16,
                       "Action-hint parent binding is missing", "catalog mismatch")
        canonical = [v for v in links if isinstance(v, dict) and v.get("rel") in {"canonical", "self"}]
        policy.require(bool(canonical), "Action-hint parent binding is missing", "catalog mismatch")
        expected = unquote(path + "/" + quote(context["key"], safe=""))
        origin = urlsplit(host)
        for link in canonical:
            url = urlsplit(link.get("href", ""))
            policy.require(url.scheme == origin.scheme == "https" and url.hostname == origin.hostname
                           and (443 if url.port is None else url.port) == (443 if origin.port is None else origin.port)
                           and not url.username and not url.password and not url.query and not url.fragment
                           and unquote(url.path) == expected,
                           "Action-hint parent binding changed", "catalog mismatch")
        value = row[FIELD]
        policy.require(value is None or isinstance(value, str) and len(value) <= 1024,
                       "Malformed action-hint value", "catalog mismatch")
        tokens = [] if value is None or value == "" else value.split(",")
        policy.require(all(re.fullmatch(r"CAN_[A-Z][A-Z0-9_]*", token) for token in tokens)
                       and len(tokens) == len(set(tokens)), "Malformed action-hint tokens", "catalog mismatch")
        allowed = "CAN_DEACTIVATE" in tokens
        result.update(status="observed", complete=True, can_deactivate=allowed, can_delete="CAN_DELETE" in tokens,
                      metadata_sha256=policy.digest(description), response_sha256=policy.digest(page),
                      reason="Deactivation hint present" if allowed else "Deactivation hint absent")
    except (ValueError, TypeError, AttributeError, KeyError) as exc:
        # Remote content and transport details never become public error text.
        # The enclosing fetch already owns the deadline and shared auth behavior.
        result.update(reason=str(exc) if isinstance(exc, policy.LifecycleError) else "Invalid action-hint contract",
                      failure_class=getattr(exc, "failure_class", "catalog mismatch"))
    return result
