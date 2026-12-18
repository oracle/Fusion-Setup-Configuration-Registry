"""Normalize complete BSTC account lookup pages against a qualified COA map.

Pure evidence checks only; authentication, receipt origin, ledger ownership and
freshness remain owning-workflow obligations. No account creation or HTTP.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import re

from bstc_existing_account import Account, AccountCheckError, Context, Page, Snapshot, _id, _text

# Matches the inspected sibling response contract, not a declaration of target
# parity. Any new response attribute requires schema/source review.
FIXED_FIELDS = frozenset((
    "AccountType", "JgzzReconFlag", "DetailBudgetingAllowedFlag", "FinancialCategory",
    "Reference5", "Reference3", "DetailPostingAllowedFlag", "Reference4", "SummaryFlag",
    "StartDateActive", "EndDateActive", "EnabledFlag", "_CODE_COMBINATION_ID",
    "_CHART_OF_ACCOUNTS_ID", "@context", "links",
))
PAGE_FIELDS = frozenset(("items", "count", "hasMore", "limit", "offset", "totalResults", "links"))
MAX_PAGES = 100
MAX_PAGE_SIZE = 500


@dataclass(frozen=True)
class Segment:
    """One enabled GL# segment, after source/configuration scope verification."""
    column_name: str
    segment_code: str
    name: str


def _normalized(value: str) -> str:
    # Fusion dynamic attributes can encode punctuation, e.g. Sub_2DAccount.
    # ADF also prefixes ordinary dynamic names with underscore: _Account and
    # _Department are not hexadecimal escapes (_Ac and _De). The inspected
    # native sibling handles digit-led escape tokens such as _2D; use that
    # bounded convention instead of consuming ordinary alphabetic name bytes.
    value = re.sub(r"_([0-9][0-9A-Fa-f])", lambda match: chr(int(match[1], 16)), value)
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def physical_mapping(definitions: tuple[Segment, ...], keys: tuple[str, ...]) -> tuple[str, ...]:
    """Map all dynamic fields bijectively to physical SEGMENT1..SEGMENT30.

    All aliases participate together. Alias precedence must never silently hide
    a second matching key or assign the same response key to two positions.
    """
    if (not isinstance(definitions, tuple) or not 1 <= len(definitions) <= 30
            or not isinstance(keys, tuple) or len(keys) != len(definitions)):
        raise AccountCheckError("A complete unique segment schema is required.")
    for key in keys:
        if not _text(key) or not _normalized(key) or key in FIXED_FIELDS:
            raise AccountCheckError("Invalid dynamic segment attribute.")
    if len(set(keys)) != len(keys):
        raise AccountCheckError("Duplicate dynamic segment attributes.")
    mapping, used = [""] * 30, set()
    for segment in definitions:
        if not isinstance(segment, Segment):
            raise AccountCheckError("Explicit physical segment definitions are required.")
        if not re.fullmatch(r"SEGMENT(?:[1-9]|[12][0-9]|30)", _text(segment.column_name)):
            raise AccountCheckError("Invalid physical segment column.")
        slot = int(segment.column_name[7:]) - 1
        if mapping[slot]:
            raise AccountCheckError("Duplicate physical segment column.")
        aliases = {_normalized(_text(value)) for value in
                   (segment.column_name, segment.segment_code, segment.name) if value != ""}
        matches = [key for key in keys if _normalized(key) in aliases]
        if len(matches) != 1 or matches[0] in used:
            raise AccountCheckError("Dynamic segment mapping is missing or ambiguous.")
        mapping[slot] = matches[0]
        used.add(matches[0])
    if used != set(keys):
        raise AccountCheckError("Unmapped dynamic segment attributes.")
    return tuple(mapping)


def _identifier(value: object) -> str:
    # JSON numeric IDs must be exact integers, never bool/float coercions.
    if type(value) is int:
        value = str(value)
    return _id(value)


def _flag(value: object) -> bool:
    if type(value) is bool:
        return value
    if type(value) is str and value in ("Y", "N"):
        return value == "Y"
    raise AccountCheckError("Missing or unsupported account eligibility flag.")


def _date(value: object) -> date | None:
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise AccountCheckError("Account eligibility date requires an exact ISO date or null.")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise AccountCheckError("Invalid account eligibility date.") from exc


def normalize_snapshot(*, context: Context, definitions: tuple[Segment, ...],
                       pages: tuple[dict, ...]) -> Snapshot:
    """Validate and normalize a bounded COA-scoped response transcript.

    Every page must be supplied, including the terminal page. The transcript
    cannot prove row visibility, a stable server snapshot, authenticity or age.
    A unique visible match is not evidence that inaccessible duplicates do not
    exist. Those remain separate deployment and workflow qualification checks.
    """
    context.validate()
    if not isinstance(pages, tuple) or not 1 <= len(pages) <= MAX_PAGES:
        raise AccountCheckError("A bounded complete lookup transcript is required.")
    # Validate definitions even when the transcript contains no account rows.
    declared_keys = tuple(field for field in context.physical_fields if field)
    if physical_mapping(definitions, declared_keys) != context.physical_fields:
        raise AccountCheckError("Context does not bind the physical segment mapping.")
    result, seen, offset, total = [], set(), 0, None
    total_present = "totalResults" in pages[0] if isinstance(pages[0], dict) else False
    for index, page in enumerate(pages):
        if not isinstance(page, dict) or set(page) - PAGE_FIELDS:
            raise AccountCheckError("Unsupported lookup page schema.")
        rows, limit, count = page.get("items"), page.get("limit"), page.get("count")
        if (type(limit) is not int or not 1 <= limit <= MAX_PAGE_SIZE
                or type(count) is not int or not isinstance(rows, list)
                or count != len(rows) or count > limit
                or type(page.get("offset")) is not int or page["offset"] != offset
                or type(page.get("hasMore")) is not bool
                or page["hasMore"] != (index < len(pages) - 1)
                or (page["hasMore"] and not rows)):
            raise AccountCheckError("Incomplete or inconsistent lookup pagination.")
        if ("totalResults" in page) != total_present:
            raise AccountCheckError("Lookup total count metadata changed between pages.")
        if total_present:
            value = page["totalResults"]
            if type(value) is not int or value < 0 or (total is not None and value != total):
                raise AccountCheckError("Lookup total count is invalid or changed.")
            total = value
        accounts = []
        for row in rows:
            if not isinstance(row, dict) or any(not isinstance(key, str) for key in row):
                raise AccountCheckError("Malformed account lookup row.")
            keys = tuple(key for key in row if key not in FIXED_FIELDS)
            if physical_mapping(definitions, keys) != context.physical_fields:
                raise AccountCheckError("Lookup physical mapping changed or differs from context.")
            ccid, coa = _identifier(row.get("_CODE_COMBINATION_ID")), _identifier(row.get("_CHART_OF_ACCOUNTS_ID"))
            if coa != context.coa_id or ccid in seen:
                raise AccountCheckError("Lookup COA scope or account identity is inconsistent.")
            seen.add(ccid)
            values = tuple("" if not field or row[field] is None else _text(row[field])
                           for field in context.physical_fields)
            required = {"EnabledFlag", "DetailPostingAllowedFlag", "SummaryFlag",
                        "StartDateActive", "EndDateActive"}
            if not required <= row.keys():
                raise AccountCheckError("Account eligibility attributes are incomplete.")
            accounts.append(Account(ccid, coa, values, _flag(row["EnabledFlag"]),
                _flag(row["DetailPostingAllowedFlag"]), _flag(row["SummaryFlag"]),
                _date(row["StartDateActive"]), _date(row["EndDateActive"])))
        result.append(Page(offset, limit, page["hasMore"], tuple(accounts)))
        offset += count
        if total is not None and (offset > total or (not page["hasMore"] and offset != total)
                                  or (page["hasMore"] and offset >= total)):
            raise AccountCheckError("Lookup total count contradicts the page transcript.")
    return Snapshot(context, tuple(result))
