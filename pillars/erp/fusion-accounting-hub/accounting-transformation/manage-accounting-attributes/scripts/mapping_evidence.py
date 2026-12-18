"""Evaluate complete accounting-attribute mapping evidence without Fusion calls or prompts."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import re
import sys

POLICY = {
    "entered_amount": ("ENTERED_CURRENCY_AMOUNT", "DEFAULT_AMOUNT"),
    "entered_currency": ("ENTERED_CURRENCY_CODE", "DEFAULT_CURRENCY"),
    "conversion_date": (None, None),
    "reversal_date": ("ACCRUAL_REVERSAL_GL_DATE", None),
    "distribution_identifier": ("DISTRIBUTION_IDENTIFIER_1", None),
    "conversion_rate": ("EXCHANGE_RATE", None),
    "conversion_rate_type": (None, None),
}
KEY = ("ApplicationId", "EventClassCode", "AccountingAttributeCode",
       "SourceApplicationId", "SourceTypeCode", "SourceCode")
FIELDS = ("RestAction", *KEY, "DefaultFlag", "AssignmentOwnerCode", "SourceOriginCode")
READ_ONLY_ASSIGNMENT_FIELDS = frozenset({
    "JournalEntryLevelCode", "AccountingAttributeName", "DatatypeCode",
    "AssignmentRequiredCode", "AssignmentGroupCode", "AssignmentLevelCode",
    "ObjectVersionNumber", "Name",
})


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    require(isinstance(value, str) and bool(value.strip()), "Expected nonempty canonical text.")
    return value


def refs(value):
    require(isinstance(value, list) and bool(value), "Missing evidence references.")
    for item in value:
        text(item)


def identity(row):
    return tuple(text(row[k]) for k in KEY)


def scope(row):
    return tuple(text(row[k]) for k in KEY[:3])


def source_key(row):
    return tuple(text(row[k]) for k in KEY[3:])


def derive_source(source):
    """Normalize an exactly resolved accountingSetupSources identity, never a formula."""
    app = text(source["SourceApplicationId"])
    require(app.isascii() and app.isdecimal() and int(app) > 0 and str(int(app)) == app,
            "Source application must be a canonical positive integer string.")
    text(source["SourceCode"])
    derived = "Y" if app == "602" else "S"
    require(source.get("SourceTypeCode") in (None, "", derived),
            f"SourceTypeCode conflicts with resolved source application {app}: expected {derived}.")
    require(source.get("SourceOriginCode") in (None, ""),
            "New ordinary/application sources do not derive a formula origin.")
    return {**source, "SourceTypeCode": derived}


def signature(row, *, artifact=False):
    require(isinstance(row, dict), "Assignment write row must be an object.")
    forbidden = READ_ONLY_ASSIGNMENT_FIELDS.intersection(row)
    require(not forbidden, "Read-only metadata must be omitted from assignment write rows: "
            + ", ".join(sorted(forbidden)))
    allowed = set(FIELDS) | ({"businessObject"} if artifact else set())
    unexpected = row.keys() - allowed
    require(not unexpected, "Unexpected fields in assignment write row: "
            + ", ".join(sorted(unexpected)))
    identity(row)
    require(row.get("RestAction") in {"POST", "PATCH", "DELETE"}, "Unsupported RestAction.")
    if row["RestAction"] == "POST" and row["SourceTypeCode"] != "F":
        derive_source(row)  # Final rows must already contain the derived type.
    if row["RestAction"] == "POST" and row["SourceTypeCode"] == "F":
        require("SourceOriginCode" in row, "Formula origin evidence is required, including an actual null.")
    require(row.get("DefaultFlag", "") in {"", "Y", "N"}, "DefaultFlag must use loader Y/N.")
    return tuple(row.get(k, "") for k in FIELDS)


def suitable_candidates(review, attribute, app, fixed):
    require(review.get("candidatesComplete") is True, "Candidate review is incomplete.")
    refs(review.get("candidateEvidenceRefs"))
    candidates = review.get("candidates")
    require(isinstance(candidates, list), "Candidate list is missing.")
    result, seen = [], set()
    for candidate in candidates:
        src = derive_source(candidate["source"])
        candidate = {**candidate, "source": src}
        key = source_key(src)
        require(key not in seen, "Duplicate candidate identity.")
        seen.add(key)
        require(key[0] == app and key[0] != "602", "Automatic candidate is outside owning context or is 602.")
        if fixed:
            require(key[2] == fixed, "Fixed source lookup contains a substitute source.")
        refs(candidate.get("evidenceRefs"))
        checks = candidate.get("checks", {})
        require(all(type(checks.get(k)) is bool for k in ("identity", "membership", "special")),
                "Required candidate eligibility check is unresolved.")
        if "kind" in checks:
            require(type(checks["kind"]) is bool, "Invalid legacy source-kind check.")
        datatype = src.get("DatatypeCode")
        level = src.get("LevelCode")
        require(datatype in {"C", "N", "D"} and level in {"H", "L", "C"}, "Source datatype/level unresolved.")
        compatible = datatype in {"C": {"C", "N"}, "N": {"N"}, "D": {"D"}}[attribute["DatatypeCode"]]
        compatible &= level in {"H": {"H"}, "L": {"H", "L"}, "C": {"H", "L", "C"}}[attribute["JournalEntryLevelCode"]]
        if not all(checks.values()) or not compatible:
            text(candidate.get("exclusionReason"))
            continue
        if fixed:
            result.append(candidate)
            continue
        require(candidate.get("businessFit") in {"supported", "unsuitable"}, "Business suitability review is incomplete.")
        text(candidate.get("businessReason"))
        refs(candidate.get("businessEvidenceRefs"))
        if candidate["businessFit"] == "unsuitable":
            continue
        require(type(candidate.get("preferred", False)) is bool, "Invalid preference flag.")
        if candidate.get("preferred"):
            refs(candidate.get("preferenceEvidenceRefs"))
        result.append(candidate)
    return result


def evaluate(evidence):
    """Evaluate automatic scopes without prompts; absent/ambiguous conditional choices skip."""
    require(isinstance(evidence, dict) and evidence.get("version") == 1, "Mapping evidence version 1 is required.")
    refs(evidence.get("requestEvidenceRefs"))
    scopes = evidence.get("scopes")
    require(isinstance(scopes, list) and bool(scopes), "Original selected event-class scope is missing.")
    selected = [(text(s["ApplicationId"]), text(s["EventClassCode"])) for s in scopes]
    require(len(set(selected)) == len(selected), "Duplicate selected event class.")
    attributes = evidence.get("attributes", {})
    require(set(attributes) == set(POLICY), "Exactly seven policy attributes must be resolved.")
    codes = set()
    for policy, (fixed_code, _) in POLICY.items():
        attr = attributes[policy]
        code = text(attr["AccountingAttributeCode"])
        require(code not in codes, "Policy attribute aliases were not canonicalized.")
        codes.add(code)
        require(not fixed_code or fixed_code == code, "Policy attribute code conflicts with catalog identity.")
        if policy in {"conversion_date", "conversion_rate_type"}:
            expected_name = {"conversion_date": "Conversion Date", "conversion_rate_type": "Conversion Rate Type"}[policy]
            require(attr.get("AccountingAttributeName") == expected_name, "Name-resolved policy attribute is not exact.")
        require(attr.get("DatatypeCode") in {"C", "N", "D"}, "Attribute datatype unresolved.")
        require(attr.get("JournalEntryLevelCode") in {"H", "L", "C"}, "Attribute journal level unresolved.")
        require(attr.get("AssignmentLevelCode") in {"EVT_CLASS_ONLY", "EVT_CLASS_JLT", "EVT_CLASS_AAD"}, "Attribute assignment level unresolved.")
        refs(attr.get("evidenceRefs"))
    expected = {(a, e, p) for a, e in selected for p in POLICY}
    reviews = evidence.get("reviews")
    require(isinstance(reviews, list), "Policy reviews are missing.")
    indexed = {}
    for review in reviews:
        key = (text(review["ApplicationId"]), text(review["EventClassCode"]), text(review["policy"]))
        require(key in expected and key not in indexed, "Duplicate or out-of-scope policy review.")
        indexed[key] = review
    explicit = evidence.get("explicitScopes", [])
    require(isinstance(explicit, list), "Explicit scope list is invalid.")
    explicit_by_scope = {}
    for item in explicit:
        key = scope(item)
        require(key[:2] in selected and key not in explicit_by_scope, "Duplicate/out-of-scope explicit instruction.")
        refs(item.get("evidenceRefs"))
        require(item.get("validated") is True, "Explicit instruction is unresolved or invalid.")
        explicit_by_scope[key] = item
    outcomes = []
    for app, event in selected:
        for policy in POLICY:
            attr = attributes[policy]
            code = attr["AccountingAttributeCode"]
            outcome = {"ApplicationId": app, "EventClassCode": event, "AccountingAttributeCode": code, "policy": policy}
            try:
                review = indexed.get((app, event, policy))
                require(review is not None, "Policy review was not performed.")
                if (app, event, code) in explicit_by_scope:
                    outcome["outcome"] = "explicit"
                else:
                    require(review.get("siblingsComplete") is True, "Persisted sibling scope is incomplete.")
                    refs(review.get("siblingEvidenceRefs"))
                    existing = review.get("existingAssignments")
                    require(isinstance(existing, list), "Persisted sibling list is missing.")
                    for row in existing:
                        identity(row)
                        require(scope(row) == (app, event, code), "Existing assignment scope mismatch.")
                    if existing:
                        outcome["outcome"] = "existing"
                    else:
                        fixed = POLICY[policy][1]
                        candidates = suitable_candidates(review, attr, app, fixed)
                        preferred = [c for c in candidates if c.get("preferred")]
                        choices = preferred or candidates
                        if not choices:
                            require(not fixed, "Required fixed source is missing or ineligible.")
                            outcome["outcome"] = "skipped_no_eligible"
                            outcome["reason"] = "Complete review found no suitable owning-application source."
                        elif len(choices) > 1:
                            require(not fixed, "Required fixed source identity is ambiguous.")
                            outcome["outcome"] = "skipped_ambiguous"
                            outcome["reason"] = "Multiple suitable sources remain; automatic conditional assignment skipped without asking."
                            outcome["candidates"] = [c["source"] for c in choices]
                        else:
                            outcome["outcome"] = "generated_fixed" if fixed else "generated_conditional"
                            outcome["source"] = {k: choices[0]["source"][k] for k in KEY[3:]}
                            outcome["DefaultFlag"] = "N" if policy == "reversal_date" else "Y"
            except (ValueError, KeyError, TypeError) as error:
                outcome.update(outcome="blocked", reason=str(error))
            outcomes.append(outcome)
    return outcomes


def validate_formula_sources(rows, evidence):
    formulas = [r for r in rows if r["RestAction"] == "POST" and r["SourceTypeCode"] == "F"]
    if not formulas:
        return
    receipts = evidence.get("formulaSources")
    require(isinstance(receipts, list), "Formula inserts require resolve_attribute_formula receipts.")
    for row in formulas:
        matches = [r for r in receipts if identity(r) == identity(row)]
        require(len(matches) == 1, "Formula finder receipt is missing or ambiguous for the assignment.")
        receipt = matches[0]
        require(receipt.get("resolver") == "resolve_attribute_formula", "Use the attribute-specific formula resolver.")
        refs(receipt.get("evidenceRefs"))
        require(receipt.get("complete") is True and receipt.get("eligible") is True,
                "Formula finder eligibility is unresolved.")
        require("SourceOriginCode" in receipt and receipt["SourceOriginCode"] == row["SourceOriginCode"],
                "Formula origin differs from the finder receipt.")
        datatype, target = receipt.get("DatatypeCode"), receipt.get("AttributeDatatypeCode")
        require(target in {"C", "N", "D"} and datatype in {"C", "N", "D"}, "Formula/attribute datatype unresolved.")
        require(datatype in {"C": {"C", "N"}, "N": {"N"}, "D": {"D"}}[target], "Formula datatype is incompatible with the attribute.")


def validate(final_data, artifact_rows=None):
    require(isinstance(final_data, dict), "Final task data is missing.")
    evidence = final_data.get("accountingAttributeEvidence")
    require(isinstance(evidence, dict), "accountingAttributeEvidence is required; passed alone is insufficient.")
    refs(evidence.get("requestEvidenceRefs"))
    intent = evidence.get("intent")
    require(intent in {"create", "patch", "delete", "replacement"}, "Original assignment intent is required.")
    rows = final_data.get("rows")
    require(isinstance(rows, list), "Final semantic rows are missing.")
    actual = Counter(signature(r) for r in rows)
    require(len(actual) == len(rows), "Duplicate final assignment rows.")
    validate_formula_sources(rows, evidence)
    requested = evidence.get("requestedRows")
    require(isinstance(requested, list), "Normalized explicitly requested rows are required (possibly empty).")
    expected = Counter(signature(r) for r in requested)
    require(len(expected) == len(requested), "Duplicate requested rows.")
    allowed = {"create": {"POST"}, "patch": {"PATCH"}, "delete": {"DELETE"},
               "replacement": {"POST", "DELETE"}}[intent]
    require(all(r["RestAction"] in allowed for r in rows), "Operation contradicts original intent.")
    if intent != "create":
        if intent in {"patch", "delete"}:
            # Scope uniqueness to this load; later loads may update the same row.
            require(len({identity(r) for r in rows}) == len(rows),
                    "Repeated assignment identity in one PATCH/DELETE load.")
        if intent == "replacement":
            refs(evidence.get("replacementEvidenceRefs"))
            require(len({(r["RestAction"], identity(r)) for r in rows}) == len(rows),
                    "Repeated assignment identity for one operation in a replacement load.")
    else:
        require(len({identity(r) for r in rows}) == len(rows), "Duplicate final assignment identity.")
        outcomes = evaluate(evidence)
        blockers = [o for o in outcomes if o["outcome"] == "blocked"]
        require(not blockers, "Mapping review unresolved: " + "; ".join(
            f"{o['EventClassCode']}/{o['policy']}: {o['reason']}" for o in blockers))
        explicit = {scope(s) for s in evidence.get("explicitScopes", [])}
        for row in requested:
            require(scope(row) in explicit, "Requested row lacks its explicit instruction receipt.")
        for outcome in outcomes:
            if outcome["outcome"].startswith("generated_"):
                key = tuple(outcome[k] for k in KEY[:3]) + source_key(outcome["source"])
                matching = [r for r in rows if identity(r) == key]
                require(len(matching) == 1, f"Missing/duplicate generated row: {outcome['EventClassCode']}/{outcome['policy']}.")
                row = matching[0]
                require(row["RestAction"] == "POST" and row.get("DefaultFlag") == outcome["DefaultFlag"], "Generated operation/default does not match derivation.")
                # Ordinary sources permit a null origin; retain its representation
                # so captured-row comparison still detects null/empty mismatches.
                require(row.get("AssignmentOwnerCode", "") in {"", "C"} and row.get("SourceOriginCode", "") in (None, ""), "Generated owner/origin is invalid.")
                expected[signature(row)] += 1
    require(actual == expected, "Final rows differ from explicit requests plus computed automatic mappings.")
    if artifact_rows is not None:
        require(all(r.get("businessObject") == "accountingAttributeAssignments" for r in artifact_rows), "Unexpected business object in prepared artifact rows.")
        require(Counter(signature(r, artifact=True) for r in artifact_rows) == actual, "Prepared artifact rows disagree with mapping evidence/final rows.")


def validate_final(value):
    """Check a supplied projection of the exact ZIP retained by core preflight.

    The executing task inspects the archive and proves projection provenance.
    Task Hook/core independently bind approval and submission to archiveSha256.
    This checker reads no files and never constructs an approval envelope.
    """
    require(isinstance(value, dict), "Final artifact validation input is required.")
    refs(value.get("artifactEvidenceRefs"))
    artifact_rows = value.get("artifactRows")
    require(isinstance(artifact_rows, list), "Prepared artifact rows are required.")
    final_data = value.get("finalData")
    require(isinstance(final_data, dict), "Final task data is missing.")
    archive_sha256 = final_data.get("archiveSha256")
    require(isinstance(archive_sha256, str) and re.fullmatch(r"[0-9a-fA-F]{64}", archive_sha256) is not None,
            "finalData.archiveSha256 must identify the verified immutable ZIP.")
    validate(final_data, artifact_rows)
    receipt = hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()
    return dict(status="passed", validationStage="final-artifact", archiveSha256=archive_sha256.lower(), evidenceSha256=receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-stdin", required=True, action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--validate-final", action="store_true",
                      help="Check finalData against rows projected from core's retained immutable ZIP before approval.")
    mode.add_argument("--derive-sources", action="store_true", help="Derive types for exactly resolved source entries before artifact preparation.")
    args = parser.parse_args()
    try:
        value = json.load(sys.stdin)
        if args.derive_sources:
            sources = value["sources"]
            require(isinstance(sources, list) and bool(sources), "Resolved sources are required.")
            normalized = []
            for source in sources:
                require(isinstance(source, dict), "Each source entry must be an object.")
                refs(source.get("evidenceRefs"))
                normalized.append(derive_source(source))
            print(json.dumps({"sources": normalized}))
            return 0
        if args.validate_final:
            print(json.dumps(validate_final(value)))
            return 0
        outcomes = evaluate(value)
        print(json.dumps({"outcomes": outcomes, "reviewComplete": not any(o["outcome"] == "blocked" for o in outcomes)}))
        return 1 if any(o["outcome"] == "blocked" for o in outcomes) else 0
    except (ValueError, KeyError, TypeError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
