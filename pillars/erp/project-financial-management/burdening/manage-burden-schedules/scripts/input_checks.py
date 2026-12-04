"""Validate supplied normal-schedule records without making Fusion requests.

Call after validating native member/header shape. This does not authorize a
load or establish reference eligibility, scope release or build impact.
"""
from datetime import datetime
import re


DECIMAL = re.compile(r"[+-]?[0-9]+(?:\.[0-9]+)?\Z")
DATE = re.compile(r"[0-9]{4}/[0-9]{2}/[0-9]{2}\Z")
UPDATE_EMPTY_MEMBERS = frozenset({
    "PJF_BURDEN_SCHEDULE_REVISION.csv", "PJF_BURDEN_SCHEDULE_TRANSLATION.csv",
    "PJF_BURDEN_SCHEDULE_RATE_MULTIPLIER.csv", "ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL.csv",
    "ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_REVISION.csv",
    "ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_PROVISIONAL_REVISION.csv",
    "ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_RATE_MULTIPLIER.csv",
})


def normalize_readiness(revision):
    """Normalize readiness from original input, preserving omission evidence.

    This must run before CSV generation: a captured CSV cannot distinguish an
    omitted user value from an explicitly supplied blank. It does not authorize
    an import or infer any other field.
    """
    if not isinstance(revision, dict):
        raise ValueError("Malformed version input")
    result = revision.copy()
    omitted = "ReadyToCompileFlag" not in revision
    if omitted:
        result["ReadyToCompileFlag"] = "Y"
    elif revision["ReadyToCompileFlag"] not in ("Y", "N"):
        raise ValueError("Invalid ReadyToCompileFlag")
    return result, {"field": "ReadyToCompileFlag", "value": result["ReadyToCompileFlag"],
                    "defaulted": omitted}


def _required(row, name, limit=None):
    value = row.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing {name}")
    if limit is not None and len(value) > limit:
        raise ValueError(f"{name} exceeds {limit} characters")
    return value


def _date(value, field):
    if not isinstance(value, str) or not DATE.fullmatch(value):
        raise ValueError(f"Invalid {field}")
    try:
        return datetime.strptime(value, "%Y/%m/%d").date()
    except ValueError as exc:
        raise ValueError(f"Invalid {field}") from exc


def _interval(row):
    start = _date(_required(row, "StartDateActive"), "StartDateActive")
    end_text = row.get("EndDateActive")
    if end_text is None:
        raise ValueError("Missing EndDateActive column")
    end = _date(end_text, "EndDateActive") if end_text else None
    if end is not None and end < start:
        raise ValueError("EndDateActive precedes StartDateActive")
    return start, end


def validate_description_update(headers, baseline_headers, baseline_translations, other_member_counts):
    """Check a single description-only update against its native baseline.

    The caller independently verifies baseline completeness, target and
    freshness, and checks the post-import state. Omitted child rows are an
    import-preservation assumption, not a verified result.
    """
    if not isinstance(headers, list) or len(headers) != 1 or not isinstance(headers[0], dict):
        raise ValueError("Exactly one update header required")
    if not isinstance(baseline_headers, list) or not all(isinstance(x, dict) for x in baseline_headers):
        raise ValueError("Complete baseline headers required")
    if (not isinstance(other_member_counts, dict) or set(other_member_counts) != UPDATE_EMPTY_MEMBERS
            or any(type(v) is not int or v != 0 for v in other_member_counts.values())):
        raise ValueError("Update package must contain no child rows")
    row = headers[0]
    name = _required(row, "IndSchName", 30)
    if row.get("IndRateScheduleType") != "F":
        raise ValueError("Description update requires a Firm schedule")
    matches = [item for item in baseline_headers if item.get("IndSchName") == name]
    if len(matches) != 1:
        raise ValueError("Existing schedule missing or ambiguous")
    prior = matches[0]
    if set(row) != set(prior):
        raise ValueError("Update header shape differs from baseline")
    description = _required(row, "Description", 250)
    if description == "ORA_DATAFIX":
        raise ValueError("Invalid description")
    if description == prior.get("Description"):
        raise ValueError("Description has not changed")
    if any(value != prior[key] for key, value in row.items() if key != "Description"):
        raise ValueError("Update changes fields outside description")
    if not isinstance(baseline_translations, list) or not all(isinstance(x, dict) for x in baseline_translations):
        raise ValueError("Complete baseline translations required")
    translations = [x for x in baseline_translations if x.get("PJF_BURDEN_SCHEDULE.IndSchName") == name]
    if not translations:
        raise ValueError("Schedule translations missing")
    languages = set()
    for translation in translations:
        language = _required(translation, "Language")
        _required(translation, "SourceLang")
        if (language in languages or translation.get("IndSchName") != name
                or translation.get("Description") != prior.get("Description")):
            raise ValueError("Translation description differs or is ambiguous")
        languages.add(language)
    return {"schedule": name, "old_description": prior.get("Description"), "new_description": description}


def validate_inputs(headers, revisions, multipliers):
    """Validate normal schedule record shape, keys and input boundaries.

    Lists contain dictionaries parsed from the already captured CSV members.
    Name/date/reference and release rules remain separate checks. No defaults
    are applied. One or more rows are accepted without implying release of a
    multi-schedule or other held operation.
    """
    if not all(isinstance(v, list) for v in (headers, revisions, multipliers)):
        raise ValueError("Record groups must be lists")
    if not headers or not revisions or not multipliers:
        raise ValueError("Missing schedule, version or multiplier group")
    if any(not isinstance(row, dict) for group in (headers, revisions, multipliers) for row in group):
        raise ValueError("Malformed record")
    schedules = {}
    for row in headers:
        name = _required(row, "IndSchName", 30)
        if name in schedules:
            raise ValueError("Duplicate schedule name")
        kind = _required(row, "IndRateScheduleType")
        if kind not in ("F", "P"):
            raise ValueError("Invalid schedule type")
        for field, limit in (("IndStructureName", 30), ("TreeStructureCode", None),
                             ("TreeCode", None), ("TreeVersionName", None), ("Name", 240)):
            _required(row, field, limit)
        description = row.get("Description")
        if not isinstance(description, str) or len(description) > 250 or description == "ORA_DATAFIX":
            raise ValueError("Invalid description")
        schedules[name] = (kind, *_interval(row))
    versions = {}
    for row in revisions:
        parent = _required(row, "PJF_BURDEN_SCHEDULE.IndSchName", 30)
        name = _required(row, "IndRateSchRevision", 30)
        key = (parent, name)
        if parent not in schedules:
            raise ValueError("Detached schedule version")
        if key in versions:
            raise ValueError("Duplicate schedule version")
        for field, limit in (("IndStructureName", 30), ("TreeStructureCode", None),
                             ("TreeCode", None), ("TreeVersionName", None), ("Name", 240)):
            _required(row, field, limit)
        if row.get("ReadyToCompileFlag") not in ("Y", "N"):
            raise ValueError("Invalid ReadyToCompileFlag")
        start, end = _interval(row)
        _, header_start, header_end = schedules[parent]
        if start < header_start or (header_end is not None and (end is None or end > header_end)):
            raise ValueError("Version outside schedule dates")
        versions[key] = (start, end)
    if set(schedules) != {parent for parent, _ in versions}:
        raise ValueError("Schedule has no version")
    for parent, (kind, _, _) in schedules.items():
        if kind == "F":
            intervals = sorted(((start, end) for (p, _), (start, end) in versions.items() if p == parent),
                               key=lambda interval: interval[0])
            for (_, prior_end), (start, _) in zip(intervals, intervals[1:]):
                if prior_end is None or start <= prior_end:
                    raise ValueError("Overlapping firm versions")
    seen = set()
    for row in multipliers:
        parent = _required(row, "PJF_BURDEN_SCHEDULE.IndSchName", 30)
        version = _required(row, "PJF_BURDEN_SCHEDULE_REVISION.IndRateSchRevision", 30)
        org = _required(row, "Name", 240)
        code = _required(row, "IndCostCode", 30)
        if (parent, version) not in versions:
            raise ValueError("Detached multiplier")
        key = (parent, version, org, code)
        if key in seen:
            raise ValueError("Duplicate multiplier key")
        seen.add(key)
        value = _required(row, "MultiplierNum")
        if not DECIMAL.fullmatch(value):
            raise ValueError("Invalid multiplier")
        integer, _, fraction = value.lstrip("+-").partition(".")
        if len(integer) > 17 or len(fraction) > 5:
            raise ValueError("Multiplier exceeds precision or scale")
    if set(versions) != {(parent, version) for parent, version, _, _ in seen}:
        raise ValueError("Version has no multiplier")
    return {"schedules": len(schedules), "versions": len(versions), "multipliers": len(seen)}
