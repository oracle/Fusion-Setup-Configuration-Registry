"""Pure business checks for standalone selling price effective periods.

validate_period_changes accepts parsed period rows and proposed changes; it does
not open files, parse packages, contact Fusion, grant approval, or produce loader
artifacts. Dates must already be canonical ISO YYYY-MM-DD strings. Baseline rows
contain StartDate, EndDate, Name, and optional preserved scalar fields (strings
or None). Changes are {action, values} for create or {action, target, values}
for update. Target is the exact StartDate/EndDate pair. Optional entity must be
"period"; translation operations are blocked pending qualified rules.

baseline_complete=True is the caller's evidence-backed assertion that baseline
covers the intended continuous comparison scope, not proof of freshness or
environment identity. No outer coverage boundary is inferred. The result is
ready only for these local business checks; all Data Loader/Task Hook checks and
approval remain required. proposedPeriods is empty on any error. Passing the
60-code-point Name ceiling does not establish database byte/character semantics.
"""

from copy import deepcopy
from datetime import date


_KEYS = {"StartDate", "EndDate"}
_FLEX = ({"AttributeCategory"} | {f"Attribute{i}" for i in range(1, 21)}
         | {f"AttributeDate{i}" for i in range(1, 6)}
         | {f"AttributeNumber{i}" for i in range(1, 6)})
_PROVENANCE = {"Language", "SourceLang"}
_FIELDS = _KEYS | {"Name"} | _FLEX | _PROVENANCE


def validate_period_changes(baseline, changes, *, baseline_complete=False):
    """Return status/errors/warnings/proposedPeriods without mutating inputs.

    An actual Name update returns UPDATE_SEMANTICS_UNVERIFIED. This function has
    no waiver parameter: a caller cannot convert approval into technical proof.
    Exact unchanged fields are preserved, including unknown existing DFF values.
    """
    errors, warnings = [], []

    def issue(code, message, **location):
        errors.append({"code": code, "message": message, **location})

    def period_key(row, location):
        parsed = []
        for field in ("StartDate", "EndDate"):
            value = row.get(field)
            try:
                if not isinstance(value, str) or len(value) != 10:
                    raise ValueError()
                day = date.fromisoformat(value)
                if day.isoformat() != value:
                    raise ValueError()
                parsed.append(day)
            except ValueError:
                issue("INVALID_DATE", "Use an explicit ISO calendar date.",
                      field=field, **location)
        if len(parsed) != 2:
            return None
        if parsed[1] < parsed[0]:
            issue("DATE_ORDER", "EndDate precedes StartDate.", **location)
            return None
        return tuple(parsed)

    def check_name(value, location):
        if not isinstance(value, str) or not value.strip():
            issue("NAME_REQUIRED", "Supply a nonblank period name.", **location)
        elif len(value) > 60:
            issue("NAME_TOO_LONG", "Name exceeds the declared 60-character ceiling.", **location)
        elif not value.isascii():
            warnings.append({"code": "MULTIBYTE_NAME_UNQUALIFIED",
                             "message": "Character count passes; database byte semantics remain unqualified.",
                             **location})

    if baseline_complete is not True:
        issue("BASELINE_INCOMPLETE", "Establish complete comparison coverage before checking conflicts.")
    if not isinstance(baseline, list) or not isinstance(changes, list):
        issue("INVALID_INPUT", "Baseline and changes must be lists.")
        return {"status": "blocked", "errors": errors, "warnings": warnings, "proposedPeriods": []}

    rows, index = [], {}
    baseline_error_count = len(errors)
    for n, row in enumerate(baseline):
        location = {"baselineIndex": n}
        if (not isinstance(row, dict) or any(not isinstance(k, str) for k in row)
                or any(v is not None and not isinstance(v, str) for v in row.values())):
            issue("INVALID_BASELINE", "Baseline rows require string keys and string or null values.", **location)
            continue
        key = period_key(row, location)
        check_name(row.get("Name"), location)
        if key is None:
            continue
        if key in index:
            issue("DUPLICATE_BASELINE_KEY", "Baseline contains duplicate date pairs.", **location)
        index[key] = len(rows)
        rows.append(deepcopy(row))

    # A malformed or ambiguous baseline cannot safely identify update targets.
    # Return its validation issues before evaluating dependent changes.
    if len(errors) != baseline_error_count:
        return {"status": "blocked", "errors": errors, "warnings": warnings, "proposedPeriods": []}

    requested_keys = set()
    for n, change in enumerate(changes):
        location = {"changeIndex": n}
        before_errors = len(errors)
        if not isinstance(change, dict) or set(change) - {"action", "target", "values", "entity"}:
            issue("INVALID_CHANGE", "Change must use the documented action/target/values fields.", **location)
            continue
        if change.get("entity", "period") != "period":
            issue("TRANSLATION_RULES_UNVERIFIED", "Only parent period operations are qualified by these checks.", **location)
            continue
        action = change.get("action")
        if action == "delete":
            issue("DELETE_UNSUPPORTED", "FSM deletion is not qualified; omission does not authorize deletion.", **location)
            continue
        if action not in ("create", "update"):
            issue("UNSUPPORTED_ACTION", "Only parent create and same-key update intent may be evaluated.", **location)
            continue
        values = change.get("values")
        if not isinstance(values, dict) or any(not isinstance(k, str) for k in values):
            issue("INVALID_VALUES", "Supply values as a field mapping.", **location)
            continue
        for field in sorted(set(values) - _FIELDS):
            issue("UNSUPPORTED_FIELD", "Field is not a supported period input.", field=field, **location)
        if action == "create":
            if "target" in change:
                issue("INVALID_TARGET", "Create uses its supplied date pair, not a separate target.", **location)
            key = period_key(values, location)
            current = {}
            check_name(values.get("Name"), location)
            if key in index:
                issue("PERIOD_ALREADY_EXISTS", "A period with this exact date pair already exists.", **location)
            if isinstance(values.get("Name"), str) and any(row.get("Name") == values["Name"] for row in rows):
                issue("DUPLICATE_NAME", "An exact matching period name already exists.", **location)
        else:
            target = change.get("target")
            if not isinstance(target, dict) or set(target) != _KEYS:
                issue("INVALID_TARGET", "Update requires exactly the original StartDate and EndDate.", **location)
                continue
            key = period_key(target, location)
            if key not in index:
                issue("PERIOD_NOT_FOUND", "No unique existing period matches the exact date pair.", **location)
                continue
            current = rows[index[key]]
            for field in _KEYS:
                if field in values and values[field] != current[field]:
                    issue("KEY_CHANGE_UNSUPPORTED", "Changing a date key is not an ordinary update.", field=field, **location)
            if "Name" in values:
                check_name(values["Name"], location)
                if values["Name"] != current["Name"]:
                    issue("UPDATE_SEMANTICS_UNVERIFIED", "Actual Name changes require separately qualified update semantics.", **location)
        if key is not None:
            if key in requested_keys:
                issue("DUPLICATE_REQUEST", "Specify each period date pair once per change set.", **location)
            requested_keys.add(key)
        for field in sorted(_FLEX & values.keys()):
            if action == "create" or field not in current or values[field] != current[field]:
                issue("DFF_CONFIGURATION_UNVERIFIED", "Changed flexfields require verified deployed configuration.", field=field, **location)
        for field in sorted(_PROVENANCE & values.keys()):
            if action == "create" or field not in current or values[field] != current[field]:
                issue("TRANSLATION_RULES_UNVERIFIED", "Translation language/provenance changes require verified rules.", field=field, **location)
        if len(errors) == before_errors and key is not None:
            if action == "create":
                index[key] = len(rows)
                rows.append(deepcopy(values))
            else:
                rows[index[key]].update(deepcopy(values))

    # The caller supplies the full intended continuous scope. No start/end
    # boundary is invented, and no period is silently shifted, split or dropped.
    if not errors:
        ordered = sorted(rows, key=lambda row: row["StartDate"])
        left = ordered[0] if ordered else None
        for right in ordered[1:]:
            end = date.fromisoformat(left["EndDate"])
            start = date.fromisoformat(right["StartDate"])
            if start <= end:
                issue("PERIOD_OVERLAP", "Inclusive period date ranges overlap.",
                      leftKey=[left["StartDate"], left["EndDate"]],
                      rightKey=[right["StartDate"], right["EndDate"]],
                      intersection=[right["StartDate"], min(left["EndDate"], right["EndDate"])])
            elif start.toordinal() != end.toordinal() + 1:
                issue("PERIOD_GAP", "Adjacent periods leave a gap in the intended continuous coverage.",
                      missingRange=[date.fromordinal(end.toordinal() + 1).isoformat(),
                                    date.fromordinal(start.toordinal() - 1).isoformat()])
            # Keep the furthest covered end when an invalid nested range is
            # present, so it cannot manufacture a gap inside a longer period.
            if right["EndDate"] > left["EndDate"]:
                left = right
    return {"status": "blocked" if errors else "ready", "errors": errors,
            "warnings": warnings, "proposedPeriods": [] if errors else rows}
