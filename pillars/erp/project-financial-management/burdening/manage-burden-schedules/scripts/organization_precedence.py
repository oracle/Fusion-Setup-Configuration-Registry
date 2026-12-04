"""Select an organization from a complete, independently collected audit.

This is a local evaluator, not a Fusion client or hierarchy verifier. Callers
must independently bind the audit to the active workflow and check freshness.
"""

from datetime import date


PRECEDENCE = ("PA_EXPENDITURE_ORG", "PA_PROJECT_ORG", "INV", "FUN_BUSINESS_UNIT", "DEPARTMENT")


def select_organization(audit, *, name, environment, as_of):
    """Return the unique eligible identity at the first matching priority.

    An incomplete collection, malformed exact-name row, or ambiguity at the
    winning priority fails closed. Higher-priority absence requires every page.
    """
    if (not isinstance(environment, str) or not environment
            or not isinstance(audit, dict) or audit.get("environment") != environment):
        raise ValueError("Audit target does not match the selected environment")
    if not isinstance(name, str) or not name:
        raise ValueError("An exact organization name is required")
    try:
        day = date.fromisoformat(as_of)
    except (TypeError, ValueError) as exc:
        raise ValueError("A real ISO effective date is required") from exc
    pages = [p for p in audit.get("readAudit", []) if p.get("stage") == "organization-search"]
    if not pages:
        raise ValueError("Complete organization-search pages are required")
    rows = []
    for index, page in enumerate(pages, 1):
        batch = page.get("rows")
        if (page.get("page") != index or page.get("status") != "read"
                or page.get("httpStatus") != 200 or not isinstance(batch, list)
                or type(page.get("count")) is not int or page["count"] != len(batch)
                or type(page.get("hasMore")) is not bool
                or page["hasMore"] != (index < len(pages))):
            raise ValueError("Organization-search collection is incomplete or malformed")
        rows.extend(batch)
    eligible = {code: set() for code in PRECEDENCE}
    details = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("Name"), str) or not row["Name"]:
            raise ValueError("Malformed organization row")
        if row.get("Name") != name:
            continue
        code = row.get("ClassificationCode")
        identity = row.get("OrganizationId")
        status = row.get("Status")
        if not isinstance(code, str) or not code or not isinstance(identity, (str, int)) or isinstance(identity, bool) or not str(identity):
            raise ValueError("Exact-name organization row lacks identity or classification")
        if status not in ("A", "I"):
            raise ValueError("Exact-name organization row has unknown status")
        if "EffectiveEndDate" not in row:
            raise ValueError("Exact-name organization row lacks effective end date")
        try:
            start = date.fromisoformat(row["EffectiveStartDate"])
            end_value = row["EffectiveEndDate"]
            end = date.max if end_value is None else date.fromisoformat(end_value)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Exact-name organization row has invalid dates") from exc
        if end < start:
            raise ValueError("Exact-name organization row has reversed dates")
        if code in eligible and status == "A" and start <= day <= end:
            identity = str(identity)
            eligible[code].add(identity)
            details.setdefault((code, identity), set()).add((start.isoformat(), None if end == date.max else end.isoformat()))
    for code in PRECEDENCE:
        if eligible[code]:
            if len(eligible[code]) != 1:
                raise ValueError("Multiple organization IDs match the selected classification")
            identity = next(iter(eligible[code]))
            intervals = details[(code, identity)]
            if len(intervals) != 1:
                raise ValueError("Selected identity has conflicting effective intervals")
            start, end = next(iter(intervals))
            return {"OrganizationId": identity, "Name": name, "ClassificationCode": code,
                    "EffectiveStartDate": start, "EffectiveEndDate": end}
    raise ValueError("No eligible organization matches the classification precedence")
