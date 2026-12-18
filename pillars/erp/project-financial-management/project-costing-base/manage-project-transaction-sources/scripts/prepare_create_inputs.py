"""Propose documented new-record business inputs before Core source capture.

Pure preparation only: no lookup, native-code conversion, CSV, network or
approval. Caller must resolve proposed meanings using current locale-bound
lookups before serialization and exact-package Core preview/approval.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
import re

PROFILE = "create_initial_ui_v1"
DFF_FIELDS = frozenset({"AttributeCategory", *("Attribute" + str(i) for i in range(1, 16))})
DEFAULTS = {
    "source": {"BatchSize": 10000},
    "document": {"CostedFlag": "No", "ImportCostAccFlag": "No", "AllowDuplicateRefFlag": "No",
                 "AllowBurdenFlag": "No", "AllowInactiveSuspAssgnFlag": "No",
                 "CostAccJournalFlag": "No", "AdjustAccJournalFlag": "No", "PurgeableFlag": "No"},
    "entry": {"AllowAdjustmentsFlag": "No", "AllowReversalFlag": "No",
              "CcProcessFlag": "No"},
}
# Optional unchecked controls can save blank in the UI. Leave their absent keys
# absent so native serialization retains blank cells; explicit choices still
# resolve through the declared lookups. The bounded Supplier invoice profile
# below is a separately qualified exception. See ora_defaulting_rules.md.
INITIALLY_DISABLED = {("document", "AllowBurdenFlag"),
                      ("document", "AdjustAccJournalFlag"), ("entry", "AllowReversalFlag")}
ALLOWED = {
    "source": DFF_FIELDS | frozenset({"UserTransactionSource", "Description", "BatchSize"}),
    "document": DFF_FIELDS | frozenset({"DocumentName", "Description", "StartDateActive", "EndDateActive",
        "CostedFlag", "ImportCostAccFlag", "AllowBurdenFlag", "AllowDuplicateRefFlag",
        "AllowEmpOrgOverrideFlag", "CostAccJournalFlag", "AdjustAccJournalFlag", "CommitmentFlag",
        "CommitmentType", "RevalidateFlag", "ExpBatchApprovalFlag", "AllowInactiveSuspAssgnFlag",
        "PurgeableFlag", "TiebackToSource"}),
    "entry": DFF_FIELDS | frozenset({"DocEntryName", "Description", "SystemLinkageFunction", "AllowAdjustmentsFlag",
        "AllowReversalFlag", "ModifyInterfaceFlag", "CcProcessFlag"}),
}
REQUIRED = {"source": {"UserTransactionSource", "BatchSize"},
            "document": {"DocumentName", "StartDateActive", "CostedFlag", "ImportCostAccFlag",
                         "AllowBurdenFlag", "AllowDuplicateRefFlag", "CostAccJournalFlag",
                         "AdjustAccJournalFlag", "PurgeableFlag"},
            "entry": {"DocEntryName", "SystemLinkageFunction", "AllowAdjustmentsFlag",
                      "AllowReversalFlag", "CcProcessFlag"}}
class PreparationError(ValueError):
    pass


def _prepare_batch_size(value):
    """Apply the declared numeric policy; never infer Fusion product bounds."""
    if type(value) is int:
        return value if -(2**63) <= value < 2**63 else None
    if type(value) is not float:
        return None
    # Keep whole-valued floats exact even where their shortest decimal text
    # differs near a long boundary. Fractional text avoids ties-to-even round().
    # The caller's original float remains in provenance.
    number = Decimal(int(value)) if value.is_integer() else Decimal(str(value))
    if not number.is_finite() or not Decimal(-(2**63)) <= number <= Decimal(2**63 - 1):
        return None
    prepared = int(number.to_integral_value(rounding=ROUND_HALF_UP))
    return prepared if -(2**63) <= prepared < 2**63 else None


def _english_choice(value, meaning):
    """Recognize the preparation profile's English meaning, never a native code."""
    return (isinstance(value, str) and not any(ord(c) < 32 for c in value)
            and value.strip().casefold() == meaning.casefold())


def _required_identity(value, field):
    """Return an exact business identity or fail before package capture."""
    if not isinstance(value, str) or not value or not value.strip() or "\x00" in value:
        raise PreparationError(field + " must be a nonblank business identity.")
    return value


def prepare_create_hierarchy_inputs(hierarchy, *, operation="create", profile=PROFILE):
    """Prepare an explicit source/document/entry collection without losing its links.

    This is the collection counterpart to :func:`prepare_create_inputs`.  It
    accepts one new-source hierarchy in three normalized collections::

        {
          "sources": [{"source": {...}}],
          "documents": [{"source_name": "Source", "document": {...}}],
          "entries": [{"source_name": "Source", "document_name": "Document",
                       "entry": {...}}],
        }

    Parent names are relationship keys, not alternate user-editable copies of
    native fields.  The helper therefore rejects an orphan, a duplicate exact
    child identity, or a source/document/entry name that conflicts with its
    supplied parent record before individual projection/default preparation.
    It applies only the documented skill creation policy, not a complete
    simulation of Fusion product eligibility or setup-page events.
    """
    if operation != "create" or profile != PROFILE:
        raise PreparationError("Only the documented new-record create preparation profile is supported.")
    if not isinstance(hierarchy, dict) or set(hierarchy) != {"sources", "documents", "entries"}:
        raise PreparationError("Hierarchy must contain only sources, documents and entries collections.")
    if any(not isinstance(hierarchy[group], list) for group in hierarchy):
        raise PreparationError("Each hierarchy collection must be a list.")

    sources = {}
    for index, row in enumerate(hierarchy["sources"]):
        if not isinstance(row, dict) or set(row) != {"source"} or not isinstance(row["source"], dict):
            raise PreparationError("sources[" + str(index) + "] must contain only a source object.")
        name = _required_identity(row["source"].get("UserTransactionSource"),
                                  "sources[" + str(index) + "].source.UserTransactionSource")
        if name in sources:
            raise PreparationError("Duplicate source identity: " + name)
        sources[name] = deepcopy(row["source"])

    documents = {}
    for index, row in enumerate(hierarchy["documents"]):
        if not isinstance(row, dict) or set(row) != {"source_name", "document"} or not isinstance(row["document"], dict):
            raise PreparationError("documents[" + str(index) + "] must contain source_name and document.")
        source_name = _required_identity(row["source_name"], "documents[" + str(index) + "].source_name")
        document_name = _required_identity(row["document"].get("DocumentName"),
                                           "documents[" + str(index) + "].document.DocumentName")
        key = (source_name, document_name)
        if key in documents:
            raise PreparationError("Duplicate document identity: " + repr(key))
        documents[key] = deepcopy(row["document"])

    entries = []
    seen_entries = set()
    counts = {}
    issues = []
    for index, row in enumerate(hierarchy["entries"]):
        if (not isinstance(row, dict) or set(row) != {"source_name", "document_name", "entry"}
                or not isinstance(row["entry"], dict)):
            raise PreparationError("entries[" + str(index) + "] must contain source_name, document_name and entry.")
        source_name = _required_identity(row["source_name"], "entries[" + str(index) + "].source_name")
        document_name = _required_identity(row["document_name"], "entries[" + str(index) + "].document_name")
        entry_name = _required_identity(row["entry"].get("DocEntryName"),
                                        "entries[" + str(index) + "].entry.DocEntryName")
        parent_key = (source_name, document_name)
        entry_key = parent_key + (entry_name,)
        if entry_key in seen_entries:
            issues.append({"field": "entries[" + str(index) + "]", "kind": "duplicate_child_identity",
                           "identity": entry_key})
        seen_entries.add(entry_key)
        if source_name not in sources:
            issues.append({"field": "entries[" + str(index) + "].source_name", "kind": "unresolved_parent_source",
                           "identity": source_name})
        if parent_key not in documents:
            issues.append({"field": "entries[" + str(index) + "].document_name", "kind": "unresolved_parent_document",
                           "identity": parent_key})
        counts[parent_key] = counts.get(parent_key, 0) + 1
        entries.append((index, parent_key, deepcopy(row["entry"])))

    for key in documents:
        if key[0] not in sources:
            issues.append({"field": "documents", "kind": "unresolved_parent_source", "identity": key[0]})
        if not counts.get(key):
            issues.append({"field": "documents", "kind": "missing_document_entry", "identity": key})

    if issues:
        return {"status": "hierarchy_validation_failed", "profile": profile,
                "issues": sorted(issues, key=lambda item: (item["kind"], repr(item["identity"]))),
                "prepared_projections": [],
                "boundary": "No package capture, mapping, target attestation or execution approval is granted"}

    prepared = []
    all_issues = []
    for index, parent_key, entry in entries:
        source_name, document_name = parent_key
        result = prepare_create_inputs({"source": sources[source_name], "document": documents[parent_key], "entry": entry},
                                       operation=operation, profile=profile,
                                       document_entry_count=counts[parent_key])
        prepared.append({"entry_index": index, "source_name": source_name, "document_name": document_name,
                         "entry_name": entry["DocEntryName"], "result": result})
        all_issues.extend({**issue, "entry_index": index} for issue in result["issues"])
    return {"status": "proposed_hierarchy_inputs", "profile": profile,
            "issues": sorted(all_issues, key=lambda item: (item["field"], item["entry_index"])),
            "prepared_projections": prepared,
            "boundary": "No package capture, mapping, target attestation or execution approval is granted"}


def _qualified_supplier_invoice_profile(values):
    """Match only the repeated saved-state profile, not a Fusion eligibility rule.

    These are English business meanings before current destination lookup, not
    native codes. No UI event, type/class correction or other branch is inferred.
    """
    # Its saved-state evidence covered blank DFF only. Populated DFF remains
    # accepted for create, without extending these two conditional proposals.
    if any(value != "" for fields in values.values()
           for field, value in fields.items() if field in DFF_FIELDS):
        return False
    expected = {
        "document": {"CommitmentFlag": "Yes", "CommitmentType": "Supplier invoice",
                     "CostedFlag": "Yes", "ImportCostAccFlag": "No", "AllowBurdenFlag": "No",
                     "AllowDuplicateRefFlag": "No", "AllowInactiveSuspAssgnFlag": "No",
                     "CostAccJournalFlag": "No", "AdjustAccJournalFlag": "No", "PurgeableFlag": "No"},
        "entry": {"SystemLinkageFunction": "Supplier Invoices", "AllowAdjustmentsFlag": "No",
                  "AllowReversalFlag": "No", "CcProcessFlag": "No"},
    }
    return (all(isinstance(values[group].get(field), str) and
                not any(ord(char) < 32 for char in values[group][field]) and
                values[group][field].strip().casefold() == meaning.casefold()
                for group, fields in expected.items() for field, meaning in fields.items()) and
            all(field not in values[group] for group, field in
                (("document", "RevalidateFlag"), ("document", "ExpBatchApprovalFlag"),
                 ("entry", "ModifyInterfaceFlag"))))


def prepare_create_inputs(inputs, *, operation="create", profile=PROFILE, document_entry_count=1):
    """Return proposed business values, provenance and shape issues, never codes.

    Native field keys identify internal mapping targets. DFF intake additionally
    accepts these exact column names as user input, without guessing labels.
    Each supplied group describes one new source/document/entry hierarchy. No
    existing-record update or UI event is simulated. Disclose the BatchSize
    normalization and the default for a blank PurgeableFlag. Preserve other
    supplied values and report policy conflicts as blocking issues.

    document_entry_count is the total intended child count for this document,
    not the count in one projected input group. Callers projecting a multi-entry
    document must supply its total count on every call, reconcile the complete
    hierarchy and refuse contradictory parent values before package capture.
    Multi-entry creation remains supported without single-entry branch proposals.
    """
    if operation != "create" or profile != PROFILE:
        raise PreparationError("Only the documented new-record create preparation profile is supported.")
    if type(document_entry_count) is not int or document_entry_count < 1:
        raise PreparationError("document_entry_count must be the positive integer total intended document child count.")
    if not isinstance(inputs, dict) or any(k not in ALLOWED for k in inputs):
        raise PreparationError("Use only source, document and entry input groups.")
    for group, fields in inputs.items():
        if not isinstance(fields, dict) or any(k not in ALLOWED[group] for k in fields):
            raise PreparationError("Unsupported business input field or group shape: " + group)
    values = {group: deepcopy(inputs.get(group, {})) for group in ALLOWED}
    provenance = {}
    issues = []
    normalizations = []
    for group, fields in values.items():
        provenance[group] = {field: {"origin": "user", "default_applied": False}
                             for field in fields}
        for field in fields.keys() & DFF_FIELDS:
            provenance[group][field].update(
                serialization="native_dff_passthrough", lookup_required=False,
                validation_owner="Fusion", runtime_verification="not_established")
        for field, value in DEFAULTS[group].items():
            archive_choice = group == "document" and field == "PurgeableFlag"
            supplied = fields.get(field)
            blank_archive_choice = archive_choice and isinstance(supplied, str) and not supplied.strip()
            if field not in fields or blank_archive_choice:
                raw_dependency = (group == "document" and field == "CostedFlag" and
                                  any(_english_choice(fields.get(key), "Yes")
                                      for key in ("CommitmentFlag", "AllowBurdenFlag")))
                if raw_dependency:
                    value = "Yes"
                fields[field] = value
                provenance[group][field] = {
                    "origin": "skill_preparation_default", "default_applied": True,
                    "condition": "absent field on new-record create only",
                    "source": "Fresh unsaved Create setup-form initial state; ora_defaulting_rules.md",
                    "qualification_date": "2026-10-31", "observed_build": "11.13.27.01.0",
                    "source_context": "Fresh user-defined source/document/entry forms; cancelled without Save",
                    "business_meaning_language": "en", "profile": profile,
                    "lookup_required": field != "BatchSize",
                    "note": ("Control was initially disabled; no event or eligibility inferred"
                             if (group, field) in INITIALLY_DISABLED else
                             "Explicit user value overrides; not a blank-cell importer default"),
                }
                if archive_choice:
                    provenance[group][field].update(
                        condition="absent or blank on new document creation",
                        source="Approved FSCR preparation policy; ora_defaulting_rules.md",
                        source_context="Prior successful import with explicit N and PNTIFAQQY predefined export",
                        note="Resolve the proposed No through FND YES_NO and disclose it before approval",
                    )
                    provenance[group][field].pop("qualification_date")
                    if blank_archive_choice:
                        provenance[group][field]["original_value"] = supplied
                if raw_dependency:
                    provenance[group][field].update(
                        condition="raw import omitted while commitment or burdened import is Yes",
                        source="Requested UI-aligned creation policy; ora_defaulting_rules.md",
                        qualification_date="2026-11-01",
                        source_context="Fresh commitment and burdened-cost creation controls",
                        note="Disclose required raw Yes proposal; an explicit conflicting value is blocked, never replaced")

    # Evaluate after every group's initial defaults, before validating targets.
    # Missing-only proposals reproduce this qualified saved profile; they are
    # neither universal Fusion defaults nor a simulation of UI event resets.
    # This separately qualified profile requires an explicit archive choice.
    if (document_entry_count == 1 and
            not provenance["document"]["PurgeableFlag"]["default_applied"] and
            _qualified_supplier_invoice_profile(values)):
        for field in ("TiebackToSource", "AllowEmpOrgOverrideFlag"):
            if field not in values["document"]:
                values["document"][field] = "No"
                provenance["document"][field] = {
                    "origin": "skill_preparation_default", "default_applied": True,
                    "condition": "absent field in qualified Supplier invoice commitment create profile",
                    "source": "Repeated matched manual saves and native readback; ora_defaulting_rules.md",
                    "qualification_date": "2026-10-31", "observed_build": "11.13.27.01.0",
                    "observed_environment": "CPTCXCSQY", "qualification_run": "TXD1031090129",
                    "qualified_pairs": ["R0A/R1A", "R0B/R1B"],
                    "document_entry_count": document_entry_count,
                    "evidence_file": "TXD1031090129-native-readback-comparison.json",
                    "evidence_file_sha256": "91aee83f226d14d7abd951d931a5a1d20edece9e3322281bcb6ea4bacb9b4ed7",
                    "native_readback_sha256": "00bb4ab3474582f05818b31b2a811a512626b141416254f7122972c663ce0409",
                    "source_context": "Two matched noncommitment/Supplier invoice manual create pairs",
                    "business_meaning_language": "en", "profile": profile, "lookup_required": True,
                    "note": "Preserve explicit input; no universal Fusion default or UI event simulation",
                }

    document = values["document"]
    commitment = _english_choice(document.get("CommitmentFlag"), "Yes")
    burdened = _english_choice(document.get("AllowBurdenFlag"), "Yes")
    if commitment and (not isinstance(document.get("CommitmentType"), str)
                       or not document["CommitmentType"].strip()):
        issues.append({"field": "document.CommitmentType", "kind": "commitment_type_required",
                       "message": "Select a commitment type when Commitment source is Yes; no type is inferred."})
    if (commitment or burdened) and not _english_choice(document.get("CostedFlag"), "Yes"):
        issues.append({"field": "document.CostedFlag", "kind": "raw_import_required",
                       "message": "Import raw cost amounts must be Yes when commitment or burdened-cost import is Yes. Explicit input was retained."})

    for group, fields in values.items():
        for field in REQUIRED[group] - fields.keys():
            issues.append({"field": group + "." + field, "kind": "missing_required_business_input"})
        for field, value in fields.items():
            issue = None
            if field in DFF_FIELDS:
                if not isinstance(value, str) or "\x00" in value:
                    issue = "native_dff_text_required"
                else:
                    try:
                        value.encode("utf-8")
                    except UnicodeEncodeError:
                        issue = "native_dff_utf8_required"
            elif field == "BatchSize":
                prepared = _prepare_batch_size(value)
                if prepared is None:
                    issue = "metadata_long_integer_required"
                elif type(value) is float:
                    fields[field] = prepared
                    evidence = {
                        "field": "source.BatchSize", "original_value": value,
                        "prepared_value": prepared,
                        "rule": "nearest_integer_half_away_from_zero",
                        "source": "ora_design_enforcement.md#processing-set-size-normalization",
                        "message": "Processing set size: requested " + str(value) + " -> prepared " + str(prepared),
                    }
                    normalizations.append(evidence)
                    provenance[group][field].update(
                        normalization_applied=True, normalization=evidence.copy(),
                        lookup_required=False)
            elif field in {"StartDateActive", "EndDateActive"}:
                if not (field == "EndDateActive" and value == ""):
                    try:
                        if not isinstance(value, str) or not re.fullmatch(r"\d{4}/\d{2}/\d{2}", value):
                            raise ValueError("Invalid shape")
                        datetime.strptime(value, "%Y/%m/%d")
                    except ValueError:
                        issue = "calendar_date_required"
            elif (not isinstance(value, str) or "\x00" in value or
                  (field != "Description" and any(ord(c) < 32 for c in value))):
                issue = "business_text_required"
            elif field != "Description" and not value.strip():
                issue = "explicit_blank_needs_serialization_review"
            if issue:
                issues.append({"field": group + "." + field, "kind": issue})
            provenance[group][field]["validation_issue"] = issue
    return {"status": "proposed_business_inputs", "profile": profile, "values": values,
            "field_provenance": provenance, "issues": sorted(issues, key=lambda i: i["field"]),
            "normalizations": normalizations,
            "next_steps": ["Resolve coded-choice meanings through their declared current lookups; preserve native DFF strings without lookup",
                           "Disclose every processing-size normalization as requested -> prepared in the existing business review; no separate confirmation conversation",
                           "Review all proposed business choices and native serialization",
                           "Prepare immutable package before Core captures source; normal Core gates still apply"],
            "boundary": "No mapping, package validation, target attestation or execution approval is granted"}
