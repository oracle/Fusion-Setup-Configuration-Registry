"""Offline CVD-HDL07B DAT and readback checks used by the task resources.

Call build_dat/validate_dat with the current ordered template and the already
resolved updatePayloadShape. Values in changed_fields/supporting_fields are
canonical business values, with Date attributes normalized to ISO. Discovery,
writability, collision checks, approval, ZIP creation and dispatch remain owned
by the existing workflow. This module performs no I/O or Fusion calls.

reconcile consumes normalized business snapshots (transport links and server
audit fields removed upstream). Parent fields are compared independently of
metadata-declared child collections, whose complete timelines must be preserved
in separate before/after receipts. Its warning distinguishes historical Name propagation
from a rename confined to the effective boundary; neither scope freezes Update.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import date, timedelta
import hashlib
import json

from date_contract import ContractError, normalize_business_date, serialize_date


def require(condition: bool, code: str) -> None:
    if not condition:
        raise ContractError(code)


def _cell(value: object) -> str:
    require(isinstance(value, (str, int, float)) and not isinstance(value, bool),
            "DAT_VALUE_INVALID")
    result = str(value)
    require(bool(result.strip()) and not any(c in result for c in "|\r\n"),
            "DAT_VALUE_INVALID")
    return result


def name_scope_disclosure(current_name: str, requested_name: str, boundary: str) -> str:
    """Include this business text in the existing immutable approval preview."""
    normalize_business_date(boundary)
    return (
        f'Change Name from "{current_name}" to "{requested_name}" with requested '
        f'effective date {boundary}. Fusion may also apply the new Name to earlier '
        'versions. Readback will report whether the rename is confined to that '
        'date onward or applies across logical history.'
    )


def build_dat(contract: dict) -> str:
    """Render the exact one-row DAT, preserving current live template order."""
    changes = contract.get("changed_fields")
    support = contract.get("supporting_fields", {})
    template = contract.get("template_fields")
    require(isinstance(changes, dict) and bool(changes), "NO_OP")
    require(isinstance(support, dict) and not changes.keys() & support.keys(),
            "CONTRACT_INCOMPLETE")
    require(isinstance(template, list) and bool(template)
            and all(isinstance(f, str) and f for f in template)
            and len(template) == len(set(template)), "CONTRACT_INCOMPLETE")
    payload = {**support, **changes}
    forbidden = {"EffectiveStartDate", "EffectiveEndDate", "BaseName",
                 "LegislativeDataGroupName", "RestAction", "effectiveOf"}
    require(not payload.keys() & forbidden
            and not any(f.endswith("Id") for f in payload), "IMMUTABLE_FIELD")
    boundary = normalize_business_date(contract["boundary"])
    current_name = _cell(contract["current_name"])
    # A surrogate parent key identifies the row, but does not replace the LDG
    # context used by native HDL to resolve business-key references (for example
    # ValueGroupName). Derive this retained scope from the selected parent, never
    # from the requested delta; changing LDG remains forbidden above.
    fields = {"EffectiveStartDate": boundary,
              "LegislativeDataGroupName": _cell(contract.get("ldg_name"))}
    if "ValueDefinitionName" in changes:
        require(_cell(changes["ValueDefinitionName"]) != current_name, "NO_OP")
        require(bool(contract.get("value_defn_id")), "CONTRACT_INCOMPLETE")
        fields["ValueDefnId"] = contract["value_defn_id"]
    else:
        require("ValueDefinitionName" not in support, "CONTRACT_INCOMPLETE")
        fields["ValueDefinitionName"] = current_name
    fields.update(payload)
    require(fields.keys() <= set(template), "TEMPLATE_MISMATCH")
    date_fields = set(contract.get("date_attributes", [])) | {"EffectiveStartDate"}
    ordered = [f for f in template if f in fields]
    values = [serialize_date("CVD-HDL07B", fields[f]) if f in date_fields
              else _cell(fields[f]) for f in ordered]
    return ("SET PURGE_FUTURE_CHANGES N\n"
            + "METADATA|ValueDefinition|" + "|".join(ordered) + "\n"
            + "MERGE|ValueDefinition|" + "|".join(values) + "\n")


def validate_dat(text: str, contract: dict) -> dict:
    """Check the actual DAT bytes' logical lines against the resolved contract."""
    require(text.splitlines() == build_dat(contract).splitlines(), "DAT_SHAPE_MISMATCH")
    return {"status": "PASS", "profile": "CVD-HDL07B", "row_count": 1}


def metadata_fingerprint(description: dict) -> str:
    """Bind the full captured describe JSON to its governed completeness receipt.

    Compute at capture, before projection/normalization, and retain that digest.
    A digest detects changes to the captured tree; it does not authenticate its
    source or prove completeness without the governed lookup's provenance.
    """
    require(isinstance(description, dict), "CONTRACT_INCOMPLETE")
    try:
        canonical = json.dumps(description, sort_keys=True, ensure_ascii=False,
                               separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ContractError("CONTRACT_INCOMPLETE") from error
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _resource_shape(description: dict, *, root: bool = False) -> dict:
    """Derive collection boundaries from the governed REST describe response.

    The caller must supply the actual operation-local metadata, not a handcrafted
    exclusion list. This offline checker validates its structure and consistency;
    authenticating its origin remains the governed lookup's responsibility.
    """
    require(isinstance(description, dict), "CONTRACT_INCOMPLETE")
    attributes = description.get("attributes")
    # CVD is a child-bearing resource even when the selected record has no
    # children. A missing/empty root mapping is never evidence of a leaf.
    if root:
        require(isinstance(description.get("children"), dict)
                and bool(description["children"]), "CONTRACT_INCOMPLETE")
    # Oracle leaf descriptors can omit children. Only accept that representation
    # within the unchanged, completeness-proven describe tree checked by reconcile.
    children = description.get("children", {})
    require(isinstance(attributes, list) and bool(attributes)
            and all(isinstance(a, dict) and isinstance(a.get("name"), str) and a["name"]
                    and isinstance(a.get("type"), str) and a["type"] for a in attributes)
            and isinstance(children, dict), "CONTRACT_INCOMPLETE")
    names = {a["name"]: a["type"] for a in attributes}
    require(len(names) == len(attributes) and not names.keys() & children.keys(),
            "CONTRACT_INCOMPLETE")
    for name, child in children.items():
        require(isinstance(name, str) and bool(name) and isinstance(child, dict)
                and isinstance(child.get("collection"), dict), "CONTRACT_INCOMPLETE")
    dates = {"EffectiveStartDate", "EffectiveEndDate"} & names.keys()
    require(not dates or (len(dates) == 2 and all(names[k] == "date" for k in dates)),
            "CONTRACT_INCOMPLETE")
    return {"dated": bool(dates),
            "children": {name: _resource_shape(child) for name, child in children.items()}}


def _parent_range(row: dict) -> dict:
    """Validate every parent slice before any lexical date comparison."""
    require(isinstance(row, dict), "CONTRACT_INCOMPLETE")
    start = normalize_business_date(row.get("EffectiveStartDate"))
    end = normalize_business_date(row.get("EffectiveEndDate"))
    require(start <= end, "CONTRACT_INCOMPLETE")
    return {**row, "EffectiveStartDate": start, "EffectiveEndDate": end}


def _collection_rows(value: object) -> list:
    """Accept normalized complete arrays or complete, zero-offset REST envelopes."""
    if isinstance(value, dict):
        rows = value.get("items")
        require(value.get("hasMore", False) is False and value.get("offset", 0) == 0
                and isinstance(rows, list) and value.get("count", len(rows)) == len(rows),
                "CONTRACT_INCOMPLETE")
    else:
        rows = value
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows),
            "CONTRACT_INCOMPLETE")
    return rows


def _ordered(rows: list) -> list:
    """Ignore server ordering, but preserve row multiplicity and every business value."""
    return sorted(rows, key=lambda row: json.dumps(row, sort_keys=True, ensure_ascii=False))


def _child_history(value: object, shape: dict) -> list:
    """Normalize complete child history recursively without filtering any slice."""
    normalized = []
    for original in _collection_rows(value):
        row = dict(original)
        if shape["dated"]:
            start = normalize_business_date(row.get("EffectiveStartDate"))
            end = normalize_business_date(row.get("EffectiveEndDate"))
            require(start <= end, "CONTRACT_INCOMPLETE")
        for field, child_shape in shape["children"].items():
            require(field in row, "CONTRACT_INCOMPLETE")
            row[field] = _child_history(row[field], child_shape)
        normalized.append(row)
    return _ordered(normalized)


def _project_children(history: list, shape: dict, as_of: str) -> list:
    """Compute the expected expansion at the actual request date, including grandchildren."""
    result = []
    for original in history:
        if shape["dated"] and not original["EffectiveStartDate"] <= as_of <= original["EffectiveEndDate"]:
            continue
        row = dict(original)
        for field, child_shape in shape["children"].items():
            row[field] = _project_children(row[field], child_shape, as_of)
        result.append(row)
    return _ordered(result)


def _check_expansion(item: dict, as_of: str, children: dict, histories: dict) -> None:
    """Reject missing, fabricated, stale, or partial projections before excluding them."""
    as_of = normalize_business_date(as_of)
    for field, shape in children.items():
        require(field in item, "CONTRACT_INCOMPLETE")
        actual = _child_history(item[field], shape)
        expected = _project_children(histories[field], shape, as_of)
        require(actual == expected, "PRESERVATION_MISMATCH")


def reconcile(evidence: dict) -> dict:
    """Compare actual before/on/after reads and the whole parent timeline.

    Evidence keys: selected, requested (REST-mapped delta), boundary, reads
    (one {as_of, item} per date), timeline_before/after, timeline_complete,
    resource_describe (the governed REST Resources description),
    metadataFingerprint and metadataProvenance (resource and complete=true,
    supplied by the full recursive metadata capture, not inferred from rows),
    selected_as_of and timeline_before_as_of/timeline_after_as_of (the actual
    expansion request dates, one date per timeline row),
    preserved_before/after (complete child timelines keyed by those fields,
    including empty collections, plus unrelated collections), and loader
    ({status: SUCCESS, loaded: 1, failed: 0}). Parent-only comparisons must not
    mistake a pre-existing child's as-of transition for an unintended mutation.
    Full child timeline comparison still catches child changes after success.
    """
    require(evidence.get("loader") == {"status": "SUCCESS", "loaded": 1, "failed": 0},
            "LOADER_RESULT_UNVERIFIED")
    selected, delta = evidence.get("selected"), evidence.get("requested")
    require(isinstance(selected, dict) and isinstance(delta, dict) and bool(delta),
            "CONTRACT_INCOMPLETE")
    require(all(selected.get(k) is not None for k in (
        "ValueDefnId", "Name", "BaseName", "LegislativeDataGroupId")),
        "CONTRACT_INCOMPLETE")
    # Validate all parent evidence, including historical rows which may otherwise
    # compare equal as malformed strings. Do not mutate the caller's receipts.
    selected = _parent_range(selected)
    reads = evidence.get("reads")
    before, after = evidence.get("timeline_before"), evidence.get("timeline_after")
    require(isinstance(reads, list) and len(reads) == 3
            and all(isinstance(r, dict) and isinstance(r.get("item"), dict) for r in reads)
            and evidence.get("timeline_complete") is True
            and isinstance(before, list) and isinstance(after, list),
            "CONTRACT_INCOMPLETE")
    reads = [{**read, "item": _parent_range(read["item"])} for read in reads]
    before, after = ([_parent_range(row) for row in rows] for rows in (before, after))
    immutable = {"ValueDefnId", "BaseName", "LegislativeDataGroupId",
                 "EffectiveStartDate", "EffectiveEndDate"}
    describe = evidence.get("resource_describe")
    provenance = evidence.get("metadataProvenance")
    require(isinstance(describe, dict) and isinstance(describe.get("Resources"), dict),
            "CONTRACT_INCOMPLETE")
    require(isinstance(provenance, dict) and provenance.get("complete") is True
            and provenance.get("resource") == "payrollCalculationValueDefinitions"
            and evidence.get("metadataFingerprint") == metadata_fingerprint(describe),
            "CONTRACT_INCOMPLETE")
    shape = _resource_shape(describe["Resources"].get("payrollCalculationValueDefinitions"),
                            root=True)
    require(shape["dated"], "CONTRACT_INCOMPLETE")
    child_fields = set(shape["children"])
    # An old caller may still send the list, but it is only a checked assertion:
    # it never controls which fields are excluded from the parent comparisons.
    if "child_collection_fields" in evidence:
        declared = evidence["child_collection_fields"]
        require(isinstance(declared, list)
                and all(isinstance(field, str) for field in declared)
                and len(declared) == len(child_fields) and set(declared) == child_fields,
                "CONTRACT_INCOMPLETE")
    require(not child_fields & (immutable | {"Name"} | delta.keys()),
            "CONTRACT_INCOMPLETE")
    preserved = {}
    for side in ("preserved_before", "preserved_after"):
        retained = evidence.get(side)
        require(isinstance(retained, dict) and {"children", "unrelated"} <= retained.keys()
                and isinstance(retained["children"], dict)
                and set(retained["children"]) == child_fields,
                "CONTRACT_INCOMPLETE")
        preserved[side] = {**retained, "children": {
            field: _child_history(retained["children"][field], child_shape)
            for field, child_shape in shape["children"].items()}}
    require(preserved["preserved_before"] == preserved["preserved_after"],
            "PRESERVATION_MISMATCH")
    _check_expansion(selected, evidence.get("selected_as_of"), shape["children"],
                     preserved["preserved_before"]["children"])

    # Remove only metadata-declared collections, not arbitrary structured parent
    # attributes. Child receipts use full, equally scoped history on both sides;
    # boundary expansions can legitimately contain different scheduled rows.
    def parent_fields(row: dict) -> dict:
        return {key: value for key, value in row.items() if key not in child_fields}

    selected = parent_fields(selected)
    require(not delta.keys() & immutable and delta.keys() <= selected.keys(),
            "CONTRACT_INCOMPLETE")
    require(all(selected[k] != v for k, v in delta.items()), "NO_OP")
    boundary = date.fromisoformat(normalize_business_date(evidence["boundary"]))
    prior, following = boundary - timedelta(days=1), boundary + timedelta(days=1)
    require(selected["EffectiveStartDate"] < boundary.isoformat()
            and selected["EffectiveEndDate"] == "4712-12-31", "UPDATE_BOUNDARY_INVALID")
    for read in reads:
        _check_expansion(read["item"], read.get("as_of"), shape["children"],
                         preserved["preserved_after"]["children"])
    by_date = {r.get("as_of"): parent_fields(r["item"]) for r in reads}
    require(set(by_date) == {prior.isoformat(), boundary.isoformat(), following.isoformat()},
            "CONTRACT_INCOMPLETE")
    scope = "unchanged"
    if "Name" in delta:
        names = [by_date[d.isoformat()].get("Name") for d in (prior, boundary, following)]
        if names == [selected["Name"], delta["Name"], delta["Name"]]:
            scope = "boundary-only"
        elif names == [delta["Name"]] * 3:
            scope = "logical-history"
        else:
            raise ContractError("READBACK_MISMATCH")
    old_slice = {**selected, "EffectiveEndDate": prior.isoformat()}
    if scope == "logical-history":
        old_slice["Name"] = delta["Name"]
    new_slice = {**selected, **delta, "EffectiveStartDate": boundary.isoformat()}
    require(by_date[prior.isoformat()] == old_slice
            and by_date[boundary.isoformat()] == new_slice
            and by_date[following.isoformat()] == new_slice, "READBACK_MISMATCH")
    for rows, side, date_key in (
        (before, "preserved_before", "timeline_before_as_of"),
        (after, "preserved_after", "timeline_after_as_of"),
    ):
        dates = evidence.get(date_key)
        require(isinstance(dates, list) and len(dates) == len(rows), "CONTRACT_INCOMPLETE")
        for row, as_of in zip(rows, dates):
            _check_expansion(row, as_of, shape["children"], preserved[side]["children"])
    before, after = [parent_fields(row) for row in before], [parent_fields(row) for row in after]
    require(before.count(selected) == 1, "CONTRACT_INCOMPLETE")
    expected = []
    for original in before:
        require(original.get("ValueDefnId") == selected["ValueDefnId"]
                and original.get("EffectiveStartDate") is not None, "CONTRACT_INCOMPLETE")
        row = deepcopy(old_slice if original == selected else original)
        if scope == "logical-history":
            row["Name"] = delta["Name"]
        expected.append(row)
    expected.append(new_slice)
    require(all(row.get("EffectiveStartDate") is not None for row in after),
            "CONTRACT_INCOMPLETE")
    sort_key = lambda row: row["EffectiveStartDate"]
    require(sorted(after, key=sort_key) == sorted(expected, key=sort_key),
            "PRESERVATION_MISMATCH")
    return {
        "status": "PASS",
        "nameApplicationScope": scope,
        "warnings": (["Fusion applied the new Name to earlier versions too; "
                      "the rename was not confined to the requested effective date."]
                     if scope == "logical-history" else []),
    }
