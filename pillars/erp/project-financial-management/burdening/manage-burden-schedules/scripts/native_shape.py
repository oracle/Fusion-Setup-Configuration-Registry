"""Check captured FSM members against the independently obtained native template.

Inputs are member/text records parsed from the final native upload artifact
and trusted template members, not paths or Loader session events.
This check does not validate business rules, references,
impact, authorization, or whether a live operation is safe.
"""

import csv
import io


CSV_MEMBERS = frozenset({
    "PJF_BURDEN_SCHEDULE.csv",
    "PJF_BURDEN_SCHEDULE_REVISION.csv",
    "PJF_BURDEN_SCHEDULE_TRANSLATION.csv",
    "PJF_BURDEN_SCHEDULE_RATE_MULTIPLIER.csv",
    "ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL.csv",
    "ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_REVISION.csv",
    "ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_PROVISIONAL_REVISION.csv",
    "ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_RATE_MULTIPLIER.csv",
})
METADATA = "ASM_SETUP_CSV_METADATA.xml"


def _members(sources):
    if not isinstance(sources, list):
        raise ValueError("Captured members must be a list")
    members = {}
    for item in sources:
        if not isinstance(item, dict):
            raise ValueError("Malformed captured member")
        name, text = item.get("member"), item.get("text")
        if not isinstance(name, str) or not isinstance(text, str):
            raise ValueError("Malformed captured member")
        if name in members:
            raise ValueError("Duplicate native member: " + name)
        members[name] = text
    if set(members) != CSV_MEMBERS | {METADATA}:
        raise ValueError("Native member set does not match the eight-member template")
    return members


def _csv_rows(text, name):
    try:
        rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except csv.Error as exc:
        raise ValueError("Invalid CSV in " + name) from exc
    if not rows or not rows[0] or any(not col for col in rows[0]):
        raise ValueError("Missing native CSV header: " + name)
    if len(set(rows[0])) != len(rows[0]):
        raise ValueError("Duplicate native CSV header: " + name)
    if any(len(row) != len(rows[0]) for row in rows[1:]):
        raise ValueError("Incorrect native CSV row width: " + name)
    return rows


def validate_shape(captured_sources, trusted_template_sources):
    """Validate member identity, original metadata, headers and row widths.

    The caller must verify template provenance, freshness and target binding.
    Both arguments must come from their already captured source snapshots.
    Returns row counts; it does not assert that the row contents are valid.
    """
    actual, template = _members(captured_sources), _members(trusted_template_sources)
    if not template[METADATA] or actual[METADATA] != template[METADATA]:
        raise ValueError("Native metadata does not match the trusted template")
    counts = {}
    for name in sorted(CSV_MEMBERS):
        expected = _csv_rows(template[name], name)
        rows = _csv_rows(actual[name], name)
        if rows[0] != expected[0]:
            raise ValueError("Native CSV header differs from template: " + name)
        counts[name] = len(rows) - 1
    return counts
