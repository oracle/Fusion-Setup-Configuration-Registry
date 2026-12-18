"""Offline CAP child-only DAT contract validation; never approval or execution.

Python 3.11+. The future handoff must first resolve people, inspect the parent,
assess privileges, and obtain the live schema through shared services. This
module neither authenticates nor treats a supplied identity as verified.
"""
from __future__ import annotations

import re

ROOT = "learningCatalogProfiles"
CHILD = "contributorCriteria"
FIELDS = ("RestAction", "sourceType", "sourceId", "learningCatalogProfileNumber")
HEADER = "METADATA|" + CHILD + "|" + "|".join(FIELDS)
MAX_PEOPLE = 20  # Local execution bound, not a claimed Fusion limit.


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _identity(number, canonical_key, person_ids):
    require(isinstance(number, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,1999}", number),
            "A safe stable CAP number is required")
    # The observed loader PARENT value is placed directly in the item URL.
    # A date-plus-number target needs its own verified mapping, not date stripping.
    require(canonical_key == number, "Number-only parent route must match the advertised canonical key")
    require(isinstance(person_ids, (list, tuple)) and 1 <= len(person_ids) <= MAX_PEOPLE,
            "Supply one to twenty resolved person identifiers")
    require(all(isinstance(pid, str) and re.fullmatch(r"[1-9][0-9]{0,29}", pid)
                for pid in person_ids), "Canonical positive text person identifiers are required")
    require(len(set(person_ids)) == len(person_ids), "Duplicate canonical people must be resolved before preparation")


def qualify_schema(schema):
    """Check the actual shared BusinessObjectSchema, not column-name inference."""
    require(schema.schema_source == "UCM_TEMPLATE" and schema.discriminator == ROOT,
            "Exact registered CAP UCM template required; no attribute fallback")
    require(schema.template_file_name == ROOT + ".dat", "Unexpected CAP DAT filename")
    section = schema.sections_by_discriminator.get(CHILD)
    require(section is not None and set(FIELDS) <= set(section.attribute_names),
            "Contributor fields are absent from the UCM template")
    component = schema.components.get(CHILD, {})
    require(component.get("ParentBusObjFileDiscriminator") == ROOT,
            "Contributor registration must identify the CAP parent")
    rows = schema.attributes.get(CHILD, ())
    require(all(isinstance(row, dict) and isinstance(row.get("AttributeName"), str) for row in rows),
            "Malformed contributor attribute metadata")
    attrs = {row["AttributeName"]: row for row in rows}
    require(len(attrs) == len(rows), "Duplicate contributor attribute metadata")
    require(all(attrs.get(field, {}).get("DataType") == "String" for field in FIELDS),
            "Contributor input types must match the qualified string contract")
    parents = [name for name, row in attrs.items() if row.get("AttributeMapKeyReferenceType") == "PARENT"]
    locals_ = [name for name, row in attrs.items() if row.get("AttributeMapKeyReferenceType") == "LOCAL"]
    require(parents == ["learningCatalogProfileNumber"], "Exact registered PARENT mapping required")
    require(locals_ == ["criteriaId"], "Exact registered generated criterion LOCAL mapping required")
    return {"mode": "existing-parent-person-add", "parentField": parents[0],
            "criterionKey": locals_[0], "combinedCreation": "unqualified",
            "writeEligible": False, "validationPurpose": "schema_qualification_only"}


def build_dat(number, canonical_key, person_ids, schema):
    """Return bytes in memory; callers must use protected non-project storage."""
    _identity(number, canonical_key, person_ids)
    qualify_schema(schema)
    return (HEADER + "\n" + "".join(
        "MERGE|contributorCriteria|POST|ORA_PERSON|" + pid + "|" + number + "\n"
        for pid in person_ids)).encode("utf-8")


def validate_dat(content, number, canonical_key, person_ids, schema):
    """Exact approved-input comparison; root rows/extra columns cannot slip in."""
    require(isinstance(content, bytes) and len(content) <= 100_000, "Bounded DAT bytes required")
    expected = build_dat(number, canonical_key, person_ids, schema)
    require(content == expected, "DAT differs from the exact child-only person-add contract")
    return {"status": "validated_offline", "rowCount": len(person_ids),
            "writeEligible": False, "validationPurpose": "dat_shape_only",
            "remainingChecks": ["fresh identities and parent baseline", "privileges",
                                "shared preflight", "CAP Task Hook", "exact artifact approval"]}
