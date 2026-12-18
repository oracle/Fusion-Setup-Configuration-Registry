#!/usr/bin/env python3
"""Build a structural Manage Tax Regimes CSV ZIP from the same-task template."""

from __future__ import annotations

import argparse
import csv
from datetime import date, datetime
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

TRANSACTION_TAX_ROOT = Path(__file__).resolve().parents[2]
if str(TRANSACTION_TAX_ROOT) not in sys.path:
    sys.path.insert(0, str(TRANSACTION_TAX_ROOT))
from path_containment import ensure_output_absent, read_bytes, validate_input_file, write_bytes_no_replace, validate_setup_archive, require_single_workspace, MAX_SETUP_BYTES
from scripts.tax_setup_policy import validate_fsm_owner_encoding

TASK_CODE = "ZX_MANAGE_TAX_REGIMES"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
REGIME_CSV = "ZX_TAX_REGIME.csv"
EXPECTED_TEMPLATE_MEMBERS = (
    METADATA,
    REGIME_CSV,
    "ORA_ZX_BU_GCO_TAX_SUB.csv",
    "ORA_ZX_BU_REGIME_USAGE.csv",
    "ZX_TAX_REGIME_TRANSLATION.csv",
    "ZX_BU_REGIME_SUBSCRIPTION.csv",
    "ZX_TAX_REGIME_SUBSCRIPTION.csv",
    "ORA_ZX_BU_REGIME_SUB_DETAIL.csv",
    "ORA_ZX_SERVICE_SUBSCRIPTION_EXCLUSION.csv",
    "ORA_ZX_BU_REGIME_TAX_PROFILE.csv",
)
RI_DEFAULT_ROUNDING_RULE = "NEAREST"
REQUIRED_ROOT_CONTROL_FIELDS = (
    "HasSubRegimeFlag",
    "TaxStatusRuleFlag",
    "ApplicabilityRuleFlag",
    "PlaceOfSupplyRuleFlag",
    "TaxCalcRuleFlag",
    "TaxableBasisThrshldFlag",
    "TaxRateThrshldFlag",
    "TaxAmtThrshldFlag",
    "TaxRateRuleFlag",
    "TaxableBasisRuleFlag",
    "DefInclusiveTaxFlag",
    "HasOtherJurisdictionsFlag",
    "AllowRoundingOverrideFlag",
    "AllowExemptionsFlag",
    "AllowExceptionsFlag",
    "AllowRecoverabilityFlag",
    "AutoPrvnFlag",
    "HasTaxDetDateRuleFlag",
    "HasExchRateDateRuleFlag",
    "HasTaxPointDateRuleFlag",
    "UseLegalMsgFlag",
    "RegnNumSameAsLeFlag",
    "DefRecSettlementOptionCode",
    "RegistrationTypeRuleFlag",
    "TaxInclusiveOverrideFlag",
    "CrossRegimeCompoundingFlag",
    "ExemptionProcessFlag",
    "BucketLevelFlag",
    "RecordTypeCode",
    "RegimeTypeFlag",
)
DEFAULT_RECORD_TYPE_CODE = "USER_DEFINED"

IN_STANDARD_GCO_VALUES = {
    **{field: "N" for field in REQUIRED_ROOT_CONTROL_FIELDS},
    "DefRecSettlementOptionCode": "IMMEDIATE",
    "ExemptionProcessFlag": "B",
    "BucketLevelFlag": "L",
    "RecordTypeCode": DEFAULT_RECORD_TYPE_CODE,
    "RegimeTypeFlag": "I",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fail(message: str) -> None:
    raise ValueError(message)


def _as_date(value: object) -> date | None:
    text = str(value or "").strip()
    if not text:
        return None
    for fmt in ("%Y/%m/%d", "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def _root_profile_active_on(row: dict, target: date | None) -> bool:
    if target is None:
        return False
    start = _as_date(row.get("EffectiveFrom"))
    end = _as_date(row.get("EffectiveTo"))
    return start is not None and start <= target and (end is None or end >= target)


def _regime_lookup_code(row: dict) -> str:
    return str(row.get("code", row.get("TaxRegimeCode", row.get("Code", ""))) or "").strip()


def _regime_lookup_date(row: dict, field: str) -> object:
    if field == "start":
        return row.get("effective_from", row.get("effectiveStartDate", row.get("EffectiveFrom", row.get("effectiveFrom"))))
    return row.get("effective_to", row.get("effectiveEndDate", row.get("EffectiveTo", row.get("effectiveTo"))))


def _geography_active_on(row: dict, as_of: date | None) -> bool:
    active_flag = str(row.get("ACTIVE_FLAG", row.get("ActiveFlag", "")) or "").strip().upper()
    status = str(row.get("STATUS", row.get("Status", "")) or "").strip().upper()
    if active_flag == "Y" or status == "ACTIVE":
        return True
    # geographiesLOV distinguishes geography validity (StartDate/EndDate)
    # from the effective dates of the returned record. A later record version
    # must not invalidate the geography for an earlier regime start.
    start = _as_date(row.get("START_DATE", row.get("StartDate")))
    end = _as_date(row.get("END_DATE", row.get("EndDate")))
    if start is None:
        start = _as_date(row.get("EFFECTIVE_START_DATE", row.get("EffectiveStartDate")))
    if end is None:
        end = _as_date(row.get("EFFECTIVE_END_DATE", row.get("EffectiveEndDate")))
    if as_of is None or (start is None and end is None):
        return False
    return (start is None or start <= as_of) and (end is None or end >= as_of)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", required=True, type=Path, help="Same-task FSM template ZIP under the active project or this task's noship test area")
    parser.add_argument("--target-environment", required=True, help="Exact Fusion environment/instance identifier for the lookup snapshots")
    parser.add_argument("--input", required=True, type=Path, help="UTF-8 JSON file under the active project or this task's noship test area, or - to read JSON from stdin")
    parser.add_argument("--lookups", required=True, type=Path, help="Fresh sanitized JSON snapshot under the active project or this task's noship test area")
    parser.add_argument("--create-profile", choices=["in-standard-gco"], help="Explicitly select the reviewed India country/GCO mapping; fills its documented root controls and GCO row")
    parser.add_argument("--existing-regime-update", action="store_true", help="Allow an exact root row already present in the complete target regime snapshot for an explicitly requested root-inclusive FSM update")
    parser.add_argument("--omit-country-geography", action="store_true", help="Deprecated compatibility option; country-level Geography* CSV fields are always left blank unless explicitly mapped by a future reviewed contract")
    parser.add_argument("--output", required=True, type=Path, help="New candidate ZIP under project artifacts/exports/baselines/decisions/blueprints or this task's noship test area, or - to stream ZIP bytes to stdout")
    parser.add_argument("--diagnostic", type=Path, help="Optional new JSON diagnostic under an approved project artifact or this task's noship test area")
    args = parser.parse_args()

    input_from_stdin = str(args.input) == "-"
    output_to_stdout = str(args.output) == "-"
    require_single_workspace((args.template, args.input, args.lookups, args.output, args.diagnostic), "manage-tax-regimes")
    args.template = validate_input_file(args.template, "manage-tax-regimes", label="Template")
    if not input_from_stdin:
        args.input = validate_input_file(args.input, "manage-tax-regimes", label="Input")
    args.lookups = validate_input_file(args.lookups, "manage-tax-regimes", label="Lookup snapshot")
    if not args.template.is_file() or (not input_from_stdin and not args.input.is_file()):
        fail("Template and file-based input must be existing regular files.")
    if not output_to_stdout:
        ensure_output_absent(args.output, "manage-tax-regimes", label="candidate output")
    if args.diagnostic:
        ensure_output_absent(args.diagnostic, "manage-tax-regimes", label="diagnostic output")

    template_bytes = read_bytes(args.template, "manage-tax-regimes", label="Template")
    input_bytes = sys.stdin.buffer.read(MAX_SETUP_BYTES + 1) if input_from_stdin else read_bytes(args.input, "manage-tax-regimes", label="Input")
    if len(input_bytes) > MAX_SETUP_BYTES:
        fail("Input exceeds the 32 MiB input limit.")
    try:
        provided = json.loads(input_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"Input must be valid UTF-8 JSON: {exc}")
    if not isinstance(provided, dict):
        fail("Input root must be an object mapping exact CSV member names to arrays of row objects.")
    for member, rows in provided.items():
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            fail(f"Input value for {member} must be an array of row objects.")

    lookups = None
    if args.lookups:
        try:
            lookups = json.loads(read_bytes(args.lookups, "manage-tax-regimes", label="Lookup snapshot").decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            fail(f"Lookup snapshot must be readable UTF-8 JSON: {exc}")
        if not isinstance(lookups, dict) or any(
            not isinstance(lookups.get(field), list)
            for field in ("country_defaults", "currencies", "territories")
        ):
            fail("Lookup snapshot requires country_defaults, currencies, and territories arrays.")
        if "geographies" in lookups and not isinstance(lookups["geographies"], list):
            fail("Optional lookup snapshot geographies must be an array of object rows.")
        for field in ("country_defaults", "currencies", "territories", "geographies"):
            if any(not isinstance(item, dict) for item in lookups.get(field, [])):
                fail(f"Lookup snapshot {field} must contain only object rows.")
        if "regimes" in lookups and (
            not isinstance(lookups["regimes"], list)
            or any(not isinstance(item, dict) for item in lookups["regimes"])
        ):
            fail("Lookup snapshot regimes must be an array of object rows when supplied.")
        if str(lookups.get("target_environment", "")).strip() != args.target_environment.strip():
            fail("Lookup snapshot target_environment must exactly match --target-environment; refresh lookups from the selected Fusion instance.")

    defaulting_applied: list[dict[str, str]] = []
    default_subscription_rows: list[dict[str, str]] = []
    lookup_blockers: list[str] = []
    regime_parent_bindings: list[dict[str, str]] = []

    # RecordTypeCode is a repository-controlled task default, never user input.
    # Normalize it consistently for every root and child CSV row that carries it.
    for member, rows in provided.items():
        for row_num, row in enumerate(rows, start=1):
            if "RecordTypeCode" in row:
                row["RecordTypeCode"] = DEFAULT_RECORD_TYPE_CODE
                defaulting_applied.append({
                    "member": member,
                    "row": str(row_num),
                    "field": "RecordTypeCode",
                    "source": f"repository task default: {DEFAULT_RECORD_TYPE_CODE}",
                })

    try:
        validate_setup_archive(template_bytes)
    except ValueError as exc:
        fail(f"Template validation rejected duplicate or unsafe member paths/content: {exc}")
    with zipfile.ZipFile(io.BytesIO(template_bytes), "r") as src:
        bad_member = src.testzip()
        if bad_member:
            fail(f"Template ZIP integrity check failed at {bad_member!r}.")
        names = src.namelist()
        if len(names) != len(set(names)) or any(
            n.startswith("/") or "\\" in n or Path(n).name != n or ".." in Path(n).parts for n in names
        ):
            fail("Template has duplicate or unsafe member paths.")
        if len(names) != len(EXPECTED_TEMPLATE_MEMBERS) or set(names) != set(EXPECTED_TEMPLATE_MEMBERS):
            fail("Template member names do not match the exact ZX_MANAGE_TAX_REGIMES template contract.")
        if names.count(METADATA) != 1:
            fail(f"Template must contain exactly one {METADATA} member.")
        csv_names = [name for name in names if name.lower().endswith(".csv")]
        if not csv_names or any(name not in csv_names for name in provided):
            fail("Input contains a non-template CSV member or template has no CSV members.")
        if REGIME_CSV not in csv_names:
            fail(f"Template is missing required root entity {REGIME_CSV}.")
        metadata_bytes = src.read(METADATA)
        if f"<ObjectShortName>{TASK_CODE}</ObjectShortName>".encode() not in metadata_bytes:
            fail("Template metadata ObjectShortName does not match ZX_MANAGE_TAX_REGIMES.")

        headers: dict[str, list[str]] = {}
        output_members: list[tuple[str, bytes]] = []
        row_counts: dict[str, int] = {}
        subscription_csv = "ORA_ZX_BU_GCO_TAX_SUB.csv"
        usage_csv = "ORA_ZX_BU_REGIME_USAGE.csv"
        translation_csv = "ZX_TAX_REGIME_TRANSLATION.csv"
        root_rows = provided.get(REGIME_CSV, [])
        # Create rows come from the reviewed task mapping, user inputs and
        # target-environment lookups. A populated setup export is never a source.
        if subscription_csv not in csv_names:
            fail(f"Template is missing {subscription_csv}, required to emit the default GCO subscription row.")
        for row_num, regime_row in enumerate(root_rows, start=1):
            country_input = str(regime_row.get("CountryCode", "") or "").strip()
            if len(country_input) > 80:
                fail(f"{REGIME_CSV} row {row_num}: country name/code exceeds the documented 80-character limit.")
            country = country_input
            territories = (lookups or {}).get("territories", [])
            if country_input and territories:
                country_matches = [
                    item for item in territories
                    if str(item.get("TERRITORY_CODE", item.get("TerritoryCode", "")) or "").strip() == country_input
                    or str(item.get("TERRITORY_SHORT_NAME", item.get("TerritoryShortName", "")) or "").strip() == country_input
                ]
                if len(country_matches) != 1:
                    fail(f"{REGIME_CSV} row {row_num}: expected exactly one territoriesLOV match for country input {country_input!r}; found {len(country_matches)}.")
                territory = country_matches[0]
                enabled = str(territory.get("ENABLED_FLAG", territory.get("EnabledFlag", "")) or "").strip().upper()
                obsolete = str(territory.get("OBSOLETE_FLAG", territory.get("ObsoleteFlag", "")) or "").strip().upper()
                if enabled != "Y" or obsolete not in {"N", ""}:
                    fail(f"{REGIME_CSV} row {row_num}: territory for {country_input!r} must be enabled and not obsolete.")
                country = str(territory.get("TERRITORY_CODE", territory.get("TerritoryCode", "")) or "").strip()
                if not country:
                    fail(f"{REGIME_CSV} row {row_num}: matched territory has no territory code.")
                regime_row["CountryCode"] = country
                defaulting_applied.append({"row": str(row_num), "field": "CountryCode", "source": f"territoriesLOV exact match for {country_input!r}"})
            elif country_input:
                if len(country_input) != 2 or not country_input.isalpha() or country_input != country_input.upper():
                    fail(f"{REGIME_CSV} row {row_num}: country name requires an exact territoriesLOV snapshot; a code must be an uppercase two-letter code.")
                lookup_blockers.append(f"Country {country_input} was accepted as a two-letter code but not checked against territoriesLOV because the snapshot is absent.")
            if country:
                unmapped_geography_values = {
                    field: str(value).strip()
                    for field, value in regime_row.items()
                    if field.startswith("Geography") and str(value or "").strip()
                }
                if unmapped_geography_values:
                    fields = ", ".join(sorted(unmapped_geography_values))
                    fail(
                        f"{REGIME_CSV} row {row_num}: country-level create mapping does not serialize Geography* fields; "
                        f"leave these unmapped fields blank until a reviewed CSV mapping requires them ({fields})."
                    )
                # Country-level FSM serializes territory identity, not a master-
                # geography ID. An empty contextual geography LOV is not proof
                # of missing country setup. Keep unmapped Geography* fields blank.
            group = str(regime_row.get("CountryOrGroupCode", "") or "").strip().upper()
            if country:
                if group and group != "COUNTRY":
                    fail(f"{REGIME_CSV} row {row_num}: CountryCode is populated but CountryOrGroupCode is {group!r}; expected COUNTRY per the confirmed task mapping.")
                if not group:
                    regime_row["CountryOrGroupCode"] = "COUNTRY"
                    defaulting_applied.append({"row": str(row_num), "field": "CountryOrGroupCode", "source": "CountryCode present => COUNTRY"})
                # Country and geography lookups validate identity and activity only.
                # The current country-level FSM create map serializes CountryCode and
                # CountryOrGroupCode; it does not map Geography* columns.
        if args.create_profile == "in-standard-gco":
            if len(root_rows) != 1:
                fail("The in-standard-gco profile builds one regime per candidate package.")
            for row_num, regime_row in enumerate(root_rows, start=1):
                if str(regime_row.get("CountryCode", "") or "").strip().upper() != "IN":
                    fail("The in-standard-gco profile is supported only for a confirmed IN country regime.")
                for field, mapped in IN_STANDARD_GCO_VALUES.items():
                    supplied = str(regime_row.get(field, "") or "").strip()
                    if supplied and supplied != mapped:
                        fail(f"{REGIME_CSV} row {row_num}: {field} conflicts with the selected in-standard-gco mapping.")
                    if not supplied:
                        regime_row[field] = mapped
                        defaulting_applied.append({"row": str(row_num), "field": field, "source": "reviewed in-standard-gco create mapping"})
                code = str(regime_row.get("TaxRegimeCode", "") or "").strip()
                start = str(regime_row.get("EffectiveFrom", "") or "").strip()
                if not provided.get(subscription_csv):
                    provided.setdefault(subscription_csv, []).append({
                        "ZX_TAX_REGIME.TaxRegimeCode": code,
                        "TaxRegimeCode": code,
                        "EffectiveFrom": start,
                        "FirstPtyOrgId": "-99",
                        "ParentFirstPtyOrgId": "-99",
                        "ViewOptionsCode": "VFC",
                        "RecordTypeCode": DEFAULT_RECORD_TYPE_CODE,
                        "SubscriptionOptionId": "0",
                    })
        # Parent and child rows come from mapped input or the explicitly selected
        # create profile. Never copy them from another regime.
        for row_num, regime_row in enumerate(root_rows, start=1):
            code = str(regime_row.get("TaxRegimeCode", "") or "").strip()
            matching = [row for row in provided.get(subscription_csv, [])
                        if str(row.get("TaxRegimeCode", "") or "").strip().upper() == code.upper()]
            if len(matching) != 1:
                fail(f"{subscription_csv}: regime {code!r} requires exactly one mapped GCO default row; found {len(matching)}.")
            gco = matching[0]
            if args.create_profile == "in-standard-gco":
                for field, expected in (("FirstPtyOrgId", "-99"), ("ParentFirstPtyOrgId", "-99"), ("ViewOptionsCode", "VFC"), ("RecordTypeCode", DEFAULT_RECORD_TYPE_CODE), ("SubscriptionOptionId", "0")):
                    if str(gco.get(field, "")).strip() != expected:
                        fail(f"{subscription_csv}: {field} conflicts with the selected in-standard-gco mapping.")
            if str(gco.get("ZX_TAX_REGIME.TaxRegimeCode", "") or "").strip().upper() != code.upper():
                fail(f"{subscription_csv}: GCO parent link must match regime {code!r}.")
            if str(gco.get("EffectiveFrom", "") or "").strip() != str(regime_row.get("EffectiveFrom", "") or "").strip():
                fail(f"{subscription_csv}: GCO effective start must match regime {code!r}.")
            for field in ("FirstPtyOrgId", "ParentFirstPtyOrgId"):
                if str(gco.get(field, "") or "").strip() != "-99":
                    fail(f"{subscription_csv}: {field} must be -99 for every Country-level regime GCO row.")
            for field in ("FirstPtyOrgId", "ParentFirstPtyOrgId", "ViewOptionsCode", "RecordTypeCode", "SubscriptionOptionId"):
                if gco.get(field) is None or not str(gco.get(field)).strip():
                    fail(f"{subscription_csv}: mapped GCO field {field} is missing for regime {code!r}.")
            default_subscription_rows.append({"TaxRegimeCode": code, "source": "explicit mapped input"})
            translations = [row for row in provided.get(translation_csv, [])
                            if str(row.get("ZX_TAX_REGIME.TaxRegimeCode", "") or "").strip().upper() == code.upper()]
            if not translations or any(not str(row.get("Language", "") or "").strip() or not str(row.get("SourceLang", "") or "").strip() for row in translations):
                fail(f"{translation_csv}: regime {code!r} requires mapped Language and SourceLang rows.")
            if any(str(row.get("TaxRegimeName", "") or "").strip() != str(regime_row.get("TaxRegimeName", "") or code).strip() for row in translations):
                fail(f"{translation_csv}: translation names must match the new regime name for {code!r}.")
        for row_num, row in enumerate(root_rows, start=1):
            regime_code = str(row.get("TaxRegimeCode", "") or "").strip()
            if not regime_code:
                fail(f"{REGIME_CSV} row {row_num} requires TaxRegimeCode (the UI marks Tax Regime Code required).")
            if regime_code != regime_code.upper():
                fail(f"{REGIME_CSV} row {row_num}: TaxRegimeCode must already be uppercase; the builder will not silently transform user input.")
            if len(regime_code) > 30:
                fail(f"{REGIME_CSV} row {row_num}: TaxRegimeCode exceeds the documented 30-character limit.")
            if not str(row.get("EffectiveFrom", "") or "").strip():
                fail(f"{REGIME_CSV} row {row_num} requires EffectiveFrom (the UI marks Start Date required).")
            try:
                datetime.strptime(str(row.get("EffectiveFrom", "")).strip(), "%Y/%m/%d")
            except ValueError:
                fail(f"{REGIME_CSV} row {row_num}: EffectiveFrom must be a valid calendar date in YYYY/MM/DD format.")
            effective_to = str(row.get("EffectiveTo", "") or "").strip()
            regimes_snapshot = lookups.get("regimes") if lookups is not None else None
            if args.existing_regime_update and regimes_snapshot is None:
                fail(f"{REGIME_CSV} row {row_num}: existing-regime update requires a complete exact regime lookup snapshot.")
            if regimes_snapshot is not None:
                existing = [item for item in regimes_snapshot if _regime_lookup_code(item) == regime_code]
                if args.existing_regime_update:
                    if len(existing) != 1:
                        fail(f"{REGIME_CSV} row {row_num}: existing-regime update requires exactly one exact target root for {regime_code!r}; found {len(existing)}.")
                    target_start = _as_date(_regime_lookup_date(existing[0], "start"))
                    source_start = _as_date(row.get("EffectiveFrom"))
                    if target_start is None or source_start is None or target_start != source_start:
                        fail(f"{REGIME_CSV} row {row_num}: root-inclusive update EffectiveFrom must match the exact existing target root.")
                elif existing:
                    fail(f"{REGIME_CSV} row {row_num}: regime code {regime_code!r} already exists in the exact lookup; use the explicit existing-regime update route only when authorized.")
            parent_code = str(row.get("ParentRegimeCode", "") or "").strip()
            if parent_code:
                if regimes_snapshot is None:
                    fail(f"{REGIME_CSV} row {row_num}: ParentRegimeCode requires a complete exact regime lookup snapshot.")
                parent_matches = [item for item in regimes_snapshot if _regime_lookup_code(item) == parent_code]
                if len(parent_matches) != 1:
                    fail(f"{REGIME_CSV} row {row_num}: ParentRegimeCode {parent_code!r} must resolve to exactly one regime; found {len(parent_matches)}.")
                parent_start = _as_date(_regime_lookup_date(parent_matches[0], "start"))
                parent_end = _as_date(_regime_lookup_date(parent_matches[0], "end"))
                child_start = _as_date(row.get("EffectiveFrom"))
                child_end = _as_date(effective_to)
                if parent_start is None:
                    fail(f"{REGIME_CSV} row {row_num}: exact parent regime {parent_code!r} has no valid effective start date in the lookup snapshot.")
                if child_start is None or child_start < parent_start:
                    fail(f"{REGIME_CSV} row {row_num}: EffectiveFrom must be on or after parent regime {parent_code!r} EffectiveFrom.")
                if parent_end is not None and (child_end is None or child_end > parent_end):
                    fail(f"{REGIME_CSV} row {row_num}: child effective interval must end on or before parent regime {parent_code!r} EffectiveTo.")
                regime_parent_bindings.append({"member": REGIME_CSV, "row": str(row_num), "binding": "ParentRegimeCode", "value": parent_code})
            if effective_to:
                try:
                    end_date = datetime.strptime(effective_to, "%Y/%m/%d").date()
                except ValueError:
                    fail(f"{REGIME_CSV} row {row_num}: EffectiveTo must be blank or a valid calendar date in YYYY/MM/DD format.")
                start_date = datetime.strptime(str(row.get("EffectiveFrom", "")).strip(), "%Y/%m/%d").date()
                if end_date < start_date:
                    fail(f"{REGIME_CSV} row {row_num}: EffectiveTo must be on or after EffectiveFrom.")
            if not str(row.get("TaxRegimeName", "") or "").strip():
                row["TaxRegimeName"] = regime_code
                defaulting_applied.append({"row": str(row_num), "field": "TaxRegimeName", "source": "Repository setup-record name default: exact TaxRegimeCode"})
            if len(str(row.get("TaxRegimeName", "") or "")) > 80:
                fail(f"{REGIME_CSV} row {row_num}: TaxRegimeName exceeds the documented 80-character limit.")
            rounding_rule = str(row.get("RoundingRuleCode", "") or "").strip()
            if rounding_rule.casefold() == "nearest" and rounding_rule != "NEAREST":
                fail(f"{REGIME_CSV} row {row_num}: 'Nearest' is a UI label, not a confirmed CSV code; supply a reviewed code such as the documented RI fallback NEAREST.")
            inclusion_value = str(row.get("DefInclusiveTaxFlag", "") or "").strip()
            if inclusion_value.casefold() == "standard noninclusive handling":
                fail(f"{REGIME_CSV} row {row_num}: the UI label 'Standard noninclusive handling' has no confirmed CSV encoding; supply a reviewed mapped value.")
            # The mapping lists these controls, but it does not establish
            # universal defaults for them. Require mapped, reviewed values.
            missing_controls = [field for field in REQUIRED_ROOT_CONTROL_FIELDS
                                if not str(row.get(field, "") or "").strip()]
            if missing_controls:
                fail(f"{REGIME_CSV} row {row_num}: mapped root controls need values: {', '.join(missing_controls)}.")
            country = str(row.get("CountryCode", "") or "").strip().upper()
            currency = str(row.get("TaxCurrencyCode", "") or "").strip().upper()
            if lookups is not None:
                if country and not str(row.get("RoundingRuleCode", "") or "").strip():
                    matches = [item for item in lookups["country_defaults"] if str(item.get("COUNTRY_CODE", item.get("countryCode", ""))).upper() == country]
                    rule = str(matches[0].get("ROUNDING_RULE_CODE", matches[0].get("roundingRuleCode", "")) or "").strip() if len(matches) == 1 else ""
                    if rule:
                        row["RoundingRuleCode"] = rule
                        defaulting_applied.append({"row": str(row_num), "field": "RoundingRuleCode", "source": f"countryTaxDefaultControls[{country}]"})
                    else:
                        row["RoundingRuleCode"] = RI_DEFAULT_ROUNDING_RULE
                        defaulting_applied.append({"row": str(row_num), "field": "RoundingRuleCode", "source": f"RI create_regimes fallback: {RI_DEFAULT_ROUNDING_RULE}; countryTaxDefaultControls had no unique value"})
                if not currency:
                    currency_candidates = [
                        item for item in lookups["currencies"]
                        if str(item.get("ISSUING_TERRITORY_CODE", item.get("IssuingTerritoryCode", ""))).upper() == country
                        and str(item.get("ENABLED_FLAG", item.get("EnabledFlag", ""))).upper() == "Y"
                        and str(item.get("CURRENCY_FLAG", item.get("CurrencyFlag", "Y"))).upper() == "Y"
                    ]
                    if len(currency_candidates) != 1:
                        fail(f"{REGIME_CSV} row {row_num}: expected exactly one enabled currency issued by {country}; found {len(currency_candidates)}. Supply TaxCurrencyCode or resolve the currency snapshot ambiguity.")
                    currency = str(currency_candidates[0].get("CURRENCY_CODE", currency_candidates[0].get("CurrencyCode", "")) or "").strip().upper()
                    if not currency:
                        fail(f"{REGIME_CSV} row {row_num}: the unique currency issued by {country} has no CURRENCY_CODE.")
                    row["TaxCurrencyCode"] = currency
                    defaulting_applied.append({"row": str(row_num), "field": "TaxCurrencyCode", "source": f"FND_CURRENCIES.ISSUING_TERRITORY_CODE[{country}]"})
                matches = [item for item in lookups["currencies"] if str(item.get("CURRENCY_CODE", item.get("CurrencyCode", ""))).upper() == currency and str(item.get("ENABLED_FLAG", item.get("EnabledFlag", ""))).upper() == "Y" and str(item.get("CURRENCY_FLAG", item.get("CurrencyFlag", "Y"))).upper() == "Y"]
                if len(matches) != 1:
                    fail(f"{REGIME_CSV} row {row_num}: expected exactly one enabled FND_CURRENCIES row for {currency}; found {len(matches)}.")
                currency_row = matches[0]
                for field, source_fields in (("TaxPrecision", ("PRECISION", "Precision")), ("MinimumAccountableUnit", ("MINIMUM_ACCOUNTABLE_UNIT", "MinimumAccountableUnit"))):
                    source_field = next((key for key in source_fields if currency_row.get(key) not in (None, "")), None)
                    if not str(row.get(field, "") or "").strip() and source_field:
                        row[field] = str(currency_row[source_field])
                        defaulting_applied.append({"row": str(row_num), "field": field, "source": f"currenciesLOV[{currency}].{source_field}"})
                    elif not str(row.get(field, "") or "").strip():
                        lookup_blockers.append(f"{field} remains unresolved for {currency}: supply an approved value or a supported lookup mapping.")
            elif country and not str(row.get("RoundingRuleCode", "") or "").strip():
                row["RoundingRuleCode"] = RI_DEFAULT_ROUNDING_RULE
                defaulting_applied.append({"row": str(row_num), "field": "RoundingRuleCode", "source": f"RI create_regimes default: {RI_DEFAULT_ROUNDING_RULE}"})

        # Bind child rows to the canonical regime key in the supplied root row.
        root_codes: dict[str, str] = {}
        for row_num, root_row in enumerate(root_rows, start=1):
            entered_code = str(root_row.get("TaxRegimeCode", "") or "").strip()
            if not entered_code:
                continue
            canonical_code = entered_code.upper()
            if canonical_code in root_codes:
                fail(f"{REGIME_CSV} contains duplicate regime codes after canonicalization: {canonical_code!r}.")
            root_codes[canonical_code] = canonical_code

        for member, rows in provided.items():
            if member == REGIME_CSV or not isinstance(rows, list):
                continue
            for row_num, child_row in enumerate(rows, start=1):
                if not isinstance(child_row, dict):
                    continue
                if "ZX_TAX_REGIME.TaxRegimeCode" not in child_row and member != "ORA_ZX_BU_GCO_TAX_SUB.csv":
                    continue
                link = str(child_row.get("ZX_TAX_REGIME.TaxRegimeCode", "") or "").strip()
                child_code = str(child_row.get("TaxRegimeCode", "") or "").strip()
                lookup_code = link or child_code
                canonical_code = root_codes.get(lookup_code.upper())
                if not canonical_code:
                    fail(f"{member} row {row_num} has no resolvable ZX_TAX_REGIME.TaxRegimeCode binding to a root regime.")
                if link != canonical_code:
                    child_row["ZX_TAX_REGIME.TaxRegimeCode"] = canonical_code
                    regime_parent_bindings.append({"member": member, "row": str(row_num), "binding": "ZX_TAX_REGIME.TaxRegimeCode", "value": canonical_code})

        usage_parent_fields = {
            "ORA_ZX_BU_REGIME_USAGE.TaxRegimeCode": "TaxRegimeCode",
            "ORA_ZX_BU_REGIME_USAGE.FirstPtyPartyTypeCode": "FirstPtyPartyTypeCode",
            "ORA_ZX_BU_REGIME_USAGE.FirstPtyBuName": "FirstPtyBuName",
            "ORA_ZX_BU_REGIME_USAGE.LegalEntityIdentifier": "LegalEntityIdentifier",
        }
        usage_children = (
            "ZX_BU_REGIME_SUBSCRIPTION.csv",
            "ZX_TAX_REGIME_SUBSCRIPTION.csv",
            "ORA_ZX_BU_REGIME_SUB_DETAIL.csv",
            "ORA_ZX_SERVICE_SUBSCRIPTION_EXCLUSION.csv",
        )
        for member in usage_children:
            child_rows = provided.get(member, [])
            if not child_rows:
                continue
            usage_rows = provided.get(usage_csv, [])
            for row_num, child_row in enumerate(child_rows, start=1):
                candidates = []
                for usage_row in usage_rows:
                    if child_row.get("ZX_TAX_REGIME.TaxRegimeCode") and str(child_row["ZX_TAX_REGIME.TaxRegimeCode"]).upper() != str(usage_row.get("ZX_TAX_REGIME.TaxRegimeCode", "")).upper():
                        continue
                    if all(
                        not str(child_row.get(binding, "") or "").strip()
                        or str(child_row.get(binding, "")).strip() == str(usage_row.get(parent_field, "") or "").strip()
                        for binding, parent_field in usage_parent_fields.items()
                    ):
                        candidates.append(usage_row)
                if len(candidates) != 1:
                    fail(f"{member} row {row_num} must bind to exactly one {usage_csv} parent row using its owner identity; found {len(candidates)}.")
                for binding, parent_field in usage_parent_fields.items():
                    child_row[binding] = str(candidates[0].get(parent_field, "") or "")

        nested_parent_bindings = {
            "ORA_ZX_BU_REGIME_SUB_DETAIL.csv": (
                "ZX_BU_REGIME_SUBSCRIPTION.csv",
                {"ZX_BU_REGIME_SUBSCRIPTION.EffectiveFrom": "EffectiveFrom", "ZX_BU_REGIME_SUBSCRIPTION.EnabledFlag": "EnabledFlag"},
            ),
            "ORA_ZX_SERVICE_SUBSCRIPTION_EXCLUSION.csv": (
                "ZX_TAX_REGIME_SUBSCRIPTION.csv",
                {"ZX_TAX_REGIME_SUBSCRIPTION.EffectiveFrom": "EffectiveFrom", "ZX_TAX_REGIME_SUBSCRIPTION.EnabledFlag": "EnabledFlag", "ZX_TAX_REGIME_SUBSCRIPTION.ProdFamilyGrpCode": "ProdFamilyGrpCode"},
            ),
        }
        for child_member, (parent_member, parent_fields) in nested_parent_bindings.items():
            child_rows = provided.get(child_member, [])
            if not child_rows:
                continue
            parent_rows = provided.get(parent_member, [])
            for row_num, child_row in enumerate(child_rows, start=1):
                candidates = []
                for parent_row in parent_rows:
                    if str(child_row.get("ZX_TAX_REGIME.TaxRegimeCode", "")).upper() != str(parent_row.get("ZX_TAX_REGIME.TaxRegimeCode", "")).upper():
                        continue
                    if any(str(child_row.get(binding, "") or "").strip() != str(parent_row.get(binding, "") or "").strip() for binding in usage_parent_fields):
                        continue
                    if all(not str(child_row.get(binding, "") or "").strip() or str(child_row.get(binding, "")).strip() == str(parent_row.get(parent_field, "") or "").strip() for binding, parent_field in parent_fields.items()):
                        candidates.append(parent_row)
                if len(candidates) != 1:
                    fail(f"{child_member} row {row_num} must bind to exactly one {parent_member} parent row using its effective-date/status identity; found {len(candidates)}.")
                for binding, parent_field in parent_fields.items():
                    child_row[binding] = str(candidates[0].get(parent_field, "") or "")
        # Every requested BU subscription must carry at least one explicitly
        # supplied nested detail row. Never infer or omit the requested owner
        # detail merely because the parent subscription row is present.
        bu_subscriptions = provided.get("ZX_BU_REGIME_SUBSCRIPTION.csv", [])
        bu_details = provided.get("ORA_ZX_BU_REGIME_SUB_DETAIL.csv", [])
        for row_num, subscription_row in enumerate(bu_subscriptions, start=1):
            matches = [
                detail_row for detail_row in bu_details
                if str(detail_row.get("ZX_TAX_REGIME.TaxRegimeCode", "") or "").strip().upper()
                == str(subscription_row.get("ZX_TAX_REGIME.TaxRegimeCode", "") or "").strip().upper()
                and all(
                    str(detail_row.get(binding, "") or "").strip()
                    == str(subscription_row.get(binding, "") or "").strip()
                    for binding in usage_parent_fields
                )
                and str(detail_row.get("ZX_BU_REGIME_SUBSCRIPTION.EffectiveFrom", "") or "").strip()
                == str(subscription_row.get("EffectiveFrom", "") or "").strip()
                and str(detail_row.get("ZX_BU_REGIME_SUBSCRIPTION.EnabledFlag", "") or "").strip()
                == str(subscription_row.get("EnabledFlag", "") or "").strip()
            ]
            if not matches:
                fail(f"ZX_BU_REGIME_SUBSCRIPTION.csv row {row_num} requires at least one matching ORA_ZX_BU_REGIME_SUB_DETAIL.csv row.")
        for name in names:
            raw = src.read(name)
            if name not in csv_names:
                output_members.append((name, raw))
                continue
            try:
                decoded = raw.decode("utf-8-sig")
                reader = csv.reader(io.StringIO(decoded, newline=""), strict=True)
                header = next(reader)
                if next(reader, None) is not None:
                    fail(f"Template CSV {name} must be an empty schema with a header row only.")
            except (UnicodeDecodeError, StopIteration, csv.Error) as exc:
                fail(f"Could not read template CSV header {name}: {exc}")
            if not header or len(header) != len(set(header)):
                fail(f"Template CSV {name} has an empty or duplicate header.")
            headers[name] = header
            rows = provided.get(name, [])
            if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                fail(f"Input value for {name} must be an array of row objects.")
            try:
                validate_fsm_owner_encoding(rows)
            except ValueError as exc:
                fail(f"{name}: {exc}")
            data = io.StringIO(newline="")
            writer = csv.writer(data, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
            writer.writerow(header)
            for row_num, row in enumerate(rows, start=1):
                # Some child input rows omit task-controlled fields entirely.
                # Apply the repository default from the template header so
                # every serialized row that carries RecordTypeCode receives it.
                if "RecordTypeCode" in header:
                    row["RecordTypeCode"] = DEFAULT_RECORD_TYPE_CODE
                    if not any(
                        item.get("member") == name
                        and item.get("row") == str(row_num)
                        and item.get("field") == "RecordTypeCode"
                        for item in defaulting_applied
                    ):
                        defaulting_applied.append({
                            "member": name,
                            "row": str(row_num),
                            "field": "RecordTypeCode",
                            "source": f"repository task default: {DEFAULT_RECORD_TYPE_CODE}",
                        })
                extras = set(row) - set(header)
                if extras:
                    fail(f"{name} row {row_num} has unknown headers: {', '.join(sorted(extras))}")
                values: list[str] = []
                for field in header:
                    value = row.get(field, "")
                    if value is None:
                        value = ""
                    if not isinstance(value, (str, int, float, bool)):
                        fail(f"{name} row {row_num} field {field} must be a scalar string/number/boolean or null.")
                    values.append(str(value))
                writer.writerow(values)
            output_members.append((name, data.getvalue().encode("utf-8")))
            row_counts[name] = len(rows)

        if row_counts.get(REGIME_CSV, 0) < 1:
            fail(f"At least one user-supplied row is required in {REGIME_CSV}.")
        for extra in set(provided) - set(csv_names):
            fail(f"Input references non-template member {extra!r}.")

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        for name, data in output_members:
            dst.writestr(name, data)
    candidate = buffer.getvalue()
    with zipfile.ZipFile(io.BytesIO(candidate), "r") as check:
        if check.namelist() != names or check.testzip() is not None:
            fail("Generated ZIP member order or integrity check failed.")
        for name in csv_names:
            rows = list(csv.reader(io.StringIO(check.read(name).decode("utf-8"), newline=""), strict=True))
            if not rows or rows[0] != headers[name] or any(len(row) != len(headers[name]) for row in rows[1:]):
                fail(f"Generated CSV shape check failed for {name}.")

    # Keep streamed candidates in memory when the caller routes bytes directly
    # into the Data Loader session; never create a disk-backed intermediate ZIP.
    if output_to_stdout:
        sys.stdout.buffer.write(candidate)
        sys.stdout.buffer.flush()
    else:
        write_bytes_no_replace(args.output, candidate, "manage-tax-regimes", label="candidate output")
    candidate_blockers = []
    if any(not str(row.get("TaxCurrencyCode", "") or "").strip() for row in root_rows):
        candidate_blockers.append("Tax currency is blank; select a currency before using currency-based precision/MAU defaulting.")
    if any(not str(row.get("TaxRegimeName", "") or "").strip() for row in root_rows):
        candidate_blockers.append("Tax Regime Name is blank; the UI marks the name as required and its exact import mapping remains unverified.")
    if any(not str(row.get("CountryOrGroupCode", "") or "").strip() or not str(row.get("CountryCode", "") or "").strip() for row in root_rows):
        candidate_blockers.append("Country scope mapping is incomplete in the candidate root row.")
    candidate_blockers.extend(lookup_blockers)
    if any(not str(row.get("RoundingRuleCode", "") or "").strip() for row in root_rows):
        candidate_blockers.append("Rounding Rule remains blank; supply a user value or allow the documented country-default / RI fallback policy to resolve it.")

    diagnostic = {
        "status": "structural_candidate",
        "task_code": TASK_CODE,
        "target_environment": args.target_environment,
        "template_sha256": sha256(template_bytes),
        "input_sha256": sha256(input_bytes),
        "candidate_sha256": sha256(candidate),
        "candidate_path": "<stdout>" if output_to_stdout else str(args.output.resolve()),
        "members": names,
        "csv_data_row_counts": row_counts,
        "metadata_preserved_byte_for_byte": True,
        "lookup_snapshot_supplied": args.lookups is not None,
        "country_geography_omitted": True,
        "country_geography_policy": "Country-level FSM uses territoriesLOV identity; geographiesLOV is not a candidate prerequisite. Geography* fields remain blank; Fusion acceptance and readback remain required.",
        "defaulting_applied": defaulting_applied,
        "default_regime_subscription_rows": default_subscription_rows,
        "regime_parent_bindings_normalized": regime_parent_bindings,
        "semantic_import_readiness": "ready_for_preview" if not candidate_blockers else "blocked",
        "blockers": candidate_blockers,
    }
    encoded = (json.dumps(diagnostic, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    if args.diagnostic:
        write_bytes_no_replace(args.diagnostic, encoded, "manage-tax-regimes", label="diagnostic output")
    (sys.stderr if output_to_stdout else sys.stdout).write(encoded.decode("utf-8"))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, zipfile.BadZipFile, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
