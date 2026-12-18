"""Validate reference evidence captured through the shared read-only REST client.

This module performs no network, authentication, or mutation operation.
"""

from datetime import date, datetime, timezone
from urllib.parse import urlsplit


ROOT = "/fscmRestApi/resources/11.13.18.05/"
CATEGORY_PATH = ROOT + "standardLookups/EXM_EXPENSE_TYPE_CATEGORY/child/lookupCodes"
BU_PATH = ROOT + "finBusinessUnitsLOV"
LEDGER_PATH = ROOT + "ledgersLOV"
GENERIC_LOOKUPS_PATH = ROOT + "genericLookups"
CARD_LOOKUP_TYPE = "EXM_CARD_EXPENSE_TYPE"
EXPENDITURE_TYPES_PATH = ROOT + "expenditureTypesLOV"
TAX_CLASSIFICATIONS_PATH = ROOT + "taxClassifications"
EXPENSE_TAX_LOOKUP_TYPE = "ZX_WEB_EXP_TAX_CLASSIFICATIONS"
EXPENSE_TEMPLATES_PATH = ROOT + "expenseTemplates"


def batch(evidence, name, environment, baseline_sha256, path):
    entry = evidence.get(name, {})
    if (not isinstance(entry, dict) or entry.get("environment") != environment
            or entry.get("baseline_sha256") != baseline_sha256
            or entry.get("path") != path or entry.get("http_status") != 200
            or entry.get("complete") is not True or not isinstance(entry.get("items"), list)):
        raise ValueError(f"{name}: complete same-environment REST evidence bound to this baseline is required")
    try:
        captured = datetime.fromisoformat(entry["captured_at"].replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - captured).total_seconds()
        if captured.tzinfo is None or not 0 <= age <= 86400:
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"{name}: capture time must be offset-aware and within 24 hours") from None
    if any(not isinstance(row, dict) for row in entry["items"]):
        raise ValueError(f"{name}: invalid REST item")
    return entry["items"]


def unique(rows, field, value, label):
    matches = [row for row in rows if str(row.get(field, "")) == str(value)]
    if len(matches) != 1:
        raise ValueError(f"{label}: expected one exact REST match; found {len(matches)}")
    return matches[0]


def effective_date(value, field, *, group="categories"):
    if value is None:
        return None
    try:
        parsed = date.fromisoformat(value) if isinstance(value, str) else None
        if parsed is None or parsed.isoformat() != value:
            raise ValueError()
    except (TypeError, ValueError):
        raise ValueError(f"{group}: {field} must be null or a valid YYYY-MM-DD date") from None
    return parsed


def categories(evidence, environment, baseline_sha256):
    rows = batch(evidence, "categories", environment, baseline_sha256, CATEGORY_PATH)
    today = datetime.now(timezone.utc).date()
    codes, labels = set(), {}
    for row in rows:
        code = row.get("LookupCode")
        if not isinstance(code, str) or not code or code in codes:
            raise ValueError("categories: missing or duplicate LookupCode")
        if "StartDateActive" not in row or "EndDateActive" not in row or row.get("EnabledFlag") not in {"Y", "N"}:
            raise ValueError("categories: missing enabled flag or effective-date attributes")
        start = effective_date(row["StartDateActive"], "StartDateActive")
        end = effective_date(row["EndDateActive"], "EndDateActive")
        if start is not None and end is not None and end < start:
            raise ValueError("categories: EndDateActive precedes StartDateActive")
        if row["EnabledFlag"] != "Y":
            continue
        if start is not None and start > today:
            continue
        if end is not None and end < today:
            continue
        codes.add(code)
        for label in (code, row.get("Meaning")):
            if label:
                key = str(label).casefold()
                if key in labels and labels[key] != code:
                    raise ValueError("categories: ambiguous business label")
                labels[key] = code
    return codes, labels


def business_unit(evidence, environment, baseline_sha256, name):
    row = unique(batch(evidence, "business_units", environment, baseline_sha256, BU_PATH),
                 "BusinessUnitName", name, "business unit")
    if not row.get("BusinessUnitId") or row.get("ActiveFlag") is not True:
        raise ValueError("business unit: an active destination business unit is required")
    return row


def ledger_name(evidence, environment, baseline_sha256, bu):
    ledger_id = bu.get("PrimaryLedgerId")
    if not ledger_id:
        raise ValueError("business unit: PrimaryLedgerId is required to resolve the expense account")
    row = unique(batch(evidence, "ledgers", environment, baseline_sha256, LEDGER_PATH),
                 "LedgerId", ledger_id, "primary ledger")
    if not isinstance(row.get("Name"), str) or not row["Name"].strip():
        raise ValueError("primary ledger: Name is required")
    return row["Name"]


def expenditure_type_name(evidence, environment, baseline_sha256, name, effective_on):
    rows = batch(evidence, "expenditure_types", environment, baseline_sha256, EXPENDITURE_TYPES_PATH)
    row = unique(rows, "ExpenditureTypeName", name, f"project expenditure type {name!r} in expenditureTypesLOV evidence")
    identifier = str(row.get("ExpenditureTypeId"))
    if not identifier.isascii() or not identifier.isdecimal() or int(identifier) <= 0:
        raise ValueError("project expenditure type: a verified positive identifier is required")
    try:
        start = date.fromisoformat(row["ExpenditureTypeStartDate"])
        end_value = row["ExpenditureTypeEndDate"]
        end = date.fromisoformat(end_value) if end_value is not None else None
        if start.isoformat() != row["ExpenditureTypeStartDate"] or (end and end.isoformat() != end_value):
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        raise ValueError("project expenditure type: valid ISO effective dates are required") from None
    if start > effective_on or (end and end < effective_on):
        raise ValueError("project expenditure type: the expenditure type must be effective for the expense type")
    return row["ExpenditureTypeName"]


def tax_classification_code(evidence, environment, baseline_sha256, business_unit, code, effective_on):
    org_id = str(business_unit["BusinessUnitId"])
    if not org_id.isascii() or not org_id.isdecimal() or int(org_id) <= 0:
        raise ValueError("tax classifications: a verified positive business-unit identifier is required")
    expected_finder = {
        "name": "LookupTypeOrgIdAndDateFinder",
        "bLookupType": EXPENSE_TAX_LOOKUP_TYPE,
        "bOrgId": int(org_id),
        "bTrxDate": effective_on.isoformat(),
    }
    entries = evidence.get("tax_classifications")
    if not isinstance(entries, list) or any(not isinstance(entry, dict) for entry in entries):
        raise ValueError("tax classifications: complete scoped evidence is required")
    scopes = [entry for entry in entries if entry.get("finder") == expected_finder
              and type(entry["finder"]["bOrgId"]) is int]
    if len(scopes) != 1:
        raise ValueError("tax classifications: expected one capture for the owning business unit and effective date")
    rows = batch({"tax_classifications": scopes[0]}, "tax_classifications", environment,
                 baseline_sha256, TAX_CLASSIFICATIONS_PATH)
    if any(row.get("LookupType") != EXPENSE_TAX_LOOKUP_TYPE for row in rows):
        raise ValueError("tax classifications: the capture contains another lookup type")
    row = unique(rows, "LookupCode", code, "expense tax classification")
    if "StartDateActive" not in row or "EndDateActive" not in row:
        raise ValueError("tax classifications: effective date attributes are required")
    start = effective_date(row["StartDateActive"], "StartDateActive", group="tax classifications")
    end = effective_date(row["EndDateActive"], "EndDateActive", group="tax classifications")
    if (start and start > effective_on) or (end and end < effective_on):
        raise ValueError("tax classifications: the requested code must be effective for the expense type")
    return row["LookupCode"]


def expense_templates(evidence, environment, baseline_sha256, business_unit):
    bu_id = str(business_unit["BusinessUnitId"])
    if not bu_id.isascii() or not bu_id.isdecimal() or int(bu_id) <= 0:
        raise ValueError("expense templates: a verified positive business-unit identifier is required")
    captures = evidence.get("expense_templates")
    if not isinstance(captures, list) or any(not isinstance(entry, dict) for entry in captures):
        raise ValueError("expense templates: complete scoped evidence is required")
    scopes = [entry for entry in captures if entry.get("org_id") == int(bu_id) and type(entry["org_id"]) is int]
    if len(scopes) != 1:
        raise ValueError("expense templates: expected one capture for the owning business unit")
    rows = batch({"expense_templates": scopes[0]}, "expense_templates", environment,
                 baseline_sha256, EXPENSE_TEMPLATES_PATH)
    if any(str(row.get("OrgId")) != bu_id
           or row.get("BusinessUnit") != business_unit["BusinessUnitName"] for row in rows):
        raise ValueError("expense templates: a returned template falls outside the selected business unit")
    return rows


def card_expense_types(evidence, environment, baseline_sha256):
    parents = batch(evidence, "card_lookup", environment, baseline_sha256, GENERIC_LOOKUPS_PATH)
    if len(parents) != 1 or parents[0].get("LookupType") != CARD_LOOKUP_TYPE:
        raise ValueError("card_lookup: expected the exact EXM_CARD_EXPENSE_TYPE lookup parent")
    links = parents[0].get("links")
    if not isinstance(links, list) or any(not isinstance(link, dict) for link in links):
        raise ValueError("card_lookup: missing lookupCodes child link")
    child = [link.get("href") for link in links if link.get("name") == "lookupCodes" and link.get("rel") == "child"]
    if len(child) != 1 or not isinstance(child[0], str):
        raise ValueError("card_lookup: expected one lookupCodes child link")
    url = urlsplit(child[0])
    origin = f"{url.scheme}://{url.netloc}"
    if (url.scheme != "https" or not url.hostname or url.username or url.password
            or evidence["card_lookup"].get("origin") != origin
            or not url.path.startswith(GENERIC_LOOKUPS_PATH + "/") or not url.path.endswith("/child/lookupCodes")
            or url.query or url.fragment):
        raise ValueError("card_lookup: unexpected lookupCodes child path")
    rows = batch(evidence, "card_expense_types", environment, baseline_sha256, url.path)
    if evidence["card_expense_types"].get("origin") != origin:
        raise ValueError("card_expense_types: lookup child origin does not match the destination.")
    codes = {}
    for row in rows:
        code = row.get("LookupCode")
        flag = row.get("EnabledFlag")
        if not isinstance(code, str) or not code or code in codes or flag not in ("Y", "N"):
            raise ValueError("card_expense_types: missing or duplicate lookup code or invalid enabled flag")
        codes[code] = flag
    return {code for code, flag in codes.items() if flag == "Y"}
