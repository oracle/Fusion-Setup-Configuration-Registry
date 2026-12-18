"""Cash Management matching-rule preflight; no network, SQL or import execution.

Sources: shared EO and implementation, UI/binding, grouping views and seed at
FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261201.1800.S. Grouping token dictionaries
are generated from that reviewed source, not copied from business exports.
Evidence receipts refer to separately verified project artifacts; a receipt is
not proof that this offline module queried Fusion or authenticated an artifact.
"""
from __future__ import annotations

import re
from typing import Any

GROUP_DOMAINS = {'StmtGroupby': [{'code': 'BANK_TRANSACTION_CODE', 'label': 'Bank Transaction Code'},
                 {'code': 'BOOKING_DATE', 'label': 'Transaction date'},
                 {'code': 'COUNTERPARTY_AGENT_IDENTIFIER',
                  'label': 'Counterparty Agent Identifier'},
                 {'code': 'COUNTERPARTY_AGENT_NAME', 'label': 'Counterparty Agent Name'},
                 {'code': 'COUNTERPARTY_IBAN', 'label': 'Counterparty IBAN'},
                 {'code': 'COUNTERPARTY_IDENTIFIER', 'label': 'Counterparty Identifier'},
                 {'code': 'COUNTERPARTY_NAME', 'label': 'Counterparty Name'},
                 {'code': 'CREDITOR_REFERENCE', 'label': 'Creditor Reference'},
                 {'code': 'CURRENCY_CODE', 'label': 'Transaction currency'},
                 {'code': 'MANDATE_IDENTIFICATION_NUMBER', 'label': 'Mandate Identification'},
                 {'code': 'MESSAGE_IDENTIFIER', 'label': 'Message Identifier'},
                 {'code': 'ORIG_BANK_ACCOUNT_ID', 'label': 'Counterparty bank account'},
                 {'code': 'PAYMENT_INFO_IDENTIFIER', 'label': 'Payment Information Identifier'},
                 {'code': 'RECON_REFERENCE', 'label': 'Reconciliation reference'},
                 {'code': 'STRUCTURED_PAYMENT_REFERENCE', 'label': 'Structured Payment Reference'},
                 {'code': 'TRX_CODE_ID', 'label': 'Transaction Code Identifier'},
                 {'code': 'TRX_TYPE', 'label': 'Transaction type'},
                 {'code': 'VALUE_DATE', 'label': 'Value date'},
                 {'code': 'VALUE_DATE_STRING', 'label': 'Value date in string format'}],
 'TrxGroupby': [{'code': 'AUTHORIZATION_REFERENCE_NUMBER',
                 'label': 'Authorization Reference Number'},
                {'code': 'BANK_DEPOSIT_NUMBER', 'label': 'Bank deposit number'},
                {'code': 'BATCH_NAME', 'label': 'Remittance batch number'},
                {'code': 'BUSINESS_UNIT_ID', 'label': 'Business unit'},
                {'code': 'COUNTERPARTY_BANK_ACCOUNT_NUM',
                 'label': 'Counterparty Bank Account Number'},
                {'code': 'COUNTERPARTY_IBAN', 'label': 'Counterparty IBAN'},
                {'code': 'CPARTY_BANK_ACCOUNT_ID', 'label': 'Counterparty bank account'},
                {'code': 'CPARTY_NAME', 'label': 'Counterparty name'},
                {'code': 'END_TO_END_IDENTIFIER', 'label': 'Payment Reference Number'},
                {'code': 'JOURNAL_LINE_DESCRIPTION', 'label': 'Journal Line Description'},
                {'code': 'LOCKBOX_NUMBER', 'label': 'Lockbox Number'},
                {'code': 'LOGICAL_GROUP_REFERENCE', 'label': 'Logical Group Number'},
                {'code': 'ORA_GL_BATCH', 'label': 'Journal Batch Name'},
                {'code': 'ORA_GL_JOURNAL', 'label': 'Journal Name'},
                {'code': 'PAYMENT_FILE_REFERENCE', 'label': 'Payment file identifier'},
                {'code': 'PAYMENT_INSTRUCTION_ID', 'label': 'Payment instruction identifier'},
                {'code': 'PAYMENT_PROCESS_REQUEST_NAME', 'label': 'Payment Process Request Name'},
                {'code': 'PAYMENT_SERVER_ORDER_NUMBER', 'label': 'Payment Server Order Number'},
                {'code': 'PAY_RECEIPT_METHOD', 'label': 'Payment method'},
                {'code': 'RECEIPT_BATCH_NAME', 'label': 'Receipt batch number'},
                {'code': 'RECEIPT_CLASS_NAME', 'label': 'Receipt class'},
                {'code': 'RECON_MATCH_DATE', 'label': 'Reconciliation match date'},
                {'code': 'RECON_MATCH_REFERENCE', 'label': 'Reconciliation reference'},
                {'code': 'RECON_MATCH_TYPE', 'label': 'Transaction type'},
                {'code': 'STRUCTURED_PAYMENT_REFERENCE', 'label': 'Structured Payment Reference'},
                {'code': 'TRANSACTION_SOURCE', 'label': 'Transaction source'},
                {'code': 'TRX_CURRENCY_CODE', 'label': 'Transaction currency'},
                {'code': 'TRX_DATE', 'label': 'Transaction date'},
                {'code': 'UNIQUE_REMITTANCE_IDENTIFIER', 'label': 'Unique Remittance Identifier'}]}
ENTITY = "CE_RECONCILIATION_RULE"
ORDINARY_SOURCES = ("ApSourceFlag", "ArSourceFlag", "ExtSourceFlag", "PaySourceFlag", "GlSourceFlag")
GROUP_SIDES = {"StmtGroupby": {"M:1", "M:M"}, "TrxGroupby": {"1:M", "M:M"}}
CRITERIA = {
    "DateMatchFlag": {"StmtGroupby": "BOOKING_DATE", "TrxGroupby": "TRX_DATE"},
    "TypeMatchFlag": {"StmtGroupby": "TRX_TYPE", "TrxGroupby": "RECON_MATCH_TYPE"},
    "ReferenceIdMatchFlag": {"StmtGroupby": "RECON_REFERENCE", "TrxGroupby": "RECON_MATCH_REFERENCE"},
}


class SemanticError(ValueError):
    """Material input needs correction or authoritative evidence."""


def normalize_group(field: str, value: Any) -> str:
    if value == "":
        return ""
    if not isinstance(value, (str, list)) or isinstance(value, bool):
        raise SemanticError(f"{field} requires selected attributes, not a scope/object value")
    tokens = value.split(",") if isinstance(value, str) else value
    if not tokens:
        return ""
    labels: dict[str, set[str]] = {}
    for item in GROUP_DOMAINS[field]:
        for label in [item["code"], item["label"]]:
            labels.setdefault(label.strip().casefold(), set()).add(item["code"])
    result = []
    for token in tokens:
        if not isinstance(token, str) or not token.strip():
            raise SemanticError(f"{field} contains a blank or nonscalar grouping attribute")
        matches = labels.get(token.strip().casefold(), set())
        if len(matches) != 1:
            raise SemanticError(f"{field} grouping attribute {token!r} is unknown or ambiguous; supply an exact qualified code")
        code = next(iter(matches))
        if code in result:
            raise SemanticError(f"{field} repeats grouping attribute {code}; correct the request")
        result.append(code)
    return ",".join(result)


def _receipt(blueprint, field, resolver, baseline, kind):
    for item in blueprint.get("prerequisites", []):
        evidence = item.get("evidence") if isinstance(item, dict) else None
        if (not isinstance(item, dict) or item.get("entity") != ENTITY
                or item.get("field") != field or item.get("resolver") != resolver
                or item.get("status") != "satisfied" or not isinstance(evidence, dict)):
            continue
        if (evidence.get("kind") == kind
                and evidence.get("baselineSha256") == baseline.archive_sha256
                and str(evidence.get("environment", "")).casefold() == baseline.metadata["ProcessEnv"].casefold()
                and re.fullmatch(r"[a-fA-F0-9]{64}", str(evidence.get("artifactSha256", "")))
                and isinstance(evidence.get("source"), str) and evidence["source"].strip()):
            return evidence
    raise SemanticError(f"{field}: obtain exact environment/baseline-bound {kind} evidence; a generic confirmation or stale receipt is insufficient")


def validate_effective_change(operation, before, blueprint, baseline):
    """Validate only requested fields and conditions affected by the request.

    A legacy grouping code preserved by an unrelated update is not reclassified
    as a user-supplied value. No business values or environment facts are filled
    from the mere existence of a baseline row.
    """
    values = operation["values"]
    create = operation["action"] == "create"
    effective = {**before, **values}
    match_type = effective.get("MatchType", "")
    if create and values.get("CeSourceFlag", "N") != "N":
        raise SemanticError("CeSourceFlag create overrides require authoritative clarification; External is ExtSourceFlag")
    if create or set(values) & (set(ORDINARY_SOURCES) | {"CeSourceFlag", "MatchType"}):
        if match_type != "M:0" and not any(effective.get(field) == "Y" for field in (*ORDINARY_SOURCES, "CeSourceFlag")):
            raise SemanticError("CE_TRX_SOURCE_REQUIRED: choose at least one intended transaction source")
        if match_type == "M:0" and any(effective.get(field) == "Y" for field in ORDINARY_SOURCES):
            raise SemanticError("M:0 clears five source flags: include those derived N changes in the normalized design")
    for field, types in GROUP_SIDES.items():
        if (create or set(values) & {field, "MatchType"}) and match_type in types and not effective.get(field):
            raise SemanticError(f"{field} is required for {match_type}; ask for the missing grouping side")
        if field in values and values[field]:
            canonical = normalize_group(field, values[field])
            if canonical != values[field]:
                raise SemanticError(f"{field} must contain normalized canonical codes before candidate build")
            resolver = "RESOLVER-STMT-GROUPING" if field == "StmtGroupby" else "RESOLVER-TRX-GROUPING"
            evidence = _receipt(blueprint, field, resolver, baseline, "selected-environment-grouping")
            codes = evidence.get("codes", [])
            if (not isinstance(codes, list) or any(not isinstance(code, str) for code in codes)
                    or not set(canonical.split(",")) <= set(codes)):
                raise SemanticError(f"{field}: selected-environment evidence does not cover every requested grouping atom")
    profile_needed = (values.get("GlSourceFlag") == "Y" and before.get("GlSourceFlag") != "Y") or (
        "TrxGroupby" in values and any(v.startswith("ORA_GL") for v in values["TrxGroupby"].split(",")))
    if profile_needed:
        receipt = _receipt(blueprint, "GlSourceFlag", "verify_recon_journal_profile", baseline, "profile-observation")
        if receipt.get("profile") != "CE_GL_RECON_ENABLED" or receipt.get("value") != "Y":
            raise SemanticError("CE_GL_RECON_ENABLED must be Y for the requested journal option; no override can invent that profile value")
    affected = set(CRITERIA) | set(GROUP_SIDES) | {"MatchType"}
    if create or set(values) & affected:
        for flag, sides in CRITERIA.items():
            if effective.get(flag) != "Y":
                continue
            for field, token in sides.items():
                if match_type in GROUP_SIDES[field] and token not in effective.get(field, "").split(","):
                    raise SemanticError(f"{flag}=Y requires {token} in {field}; ask whether to change the criterion or grouping")
    if "JoinCondition" in values and values["JoinCondition"]:
        evidence = _receipt(blueprint, "JoinCondition", "MAPPING-ADVANCED-CRITERIA", baseline, "ui-generated-predicate")
        if evidence.get("predicate") != values["JoinCondition"] or not str(evidence.get("typedIntent", "")).strip():
            raise SemanticError("Advanced predicate must match its UI-generated artifact and resolved typed business intent exactly")


def install(namespace):
    """Extend the existing seven-command protocol without changing its owners."""
    if namespace.get("_ce_matching_rule_semantics_installed"):
        return
    original_normalize = namespace["_normalize_field_value"]
    original_field_validate = namespace["_validate_field_value"]
    original_blueprint = namespace["_normalized_blueprint"]
    original_validate = namespace["_validate_blueprint"]
    error = namespace["AdapterError"]

    def normalize(entity, field, value, operation_id):
        try:
            if entity["name"] == ENTITY and field in GROUP_DOMAINS:
                return normalize_group(field, value)
            return original_normalize(entity, field, value, operation_id)
        except SemanticError as exc:
            raise error(str(exc)) from exc

    def validate_field(entity, field, value, operation_id):
        original_field_validate(entity, field, value, operation_id)
        if entity["name"] == ENTITY and field in GROUP_DOMAINS and value:
            try:
                if normalize_group(field, value) != value:
                    raise SemanticError(f"{field} must contain canonical grouping codes")
            except SemanticError as exc:
                raise error(str(exc)) from exc

    def normalized_blueprint(contract, design):
        result = original_blueprint(contract, design)
        for operation in result["operations"]:
            if operation.get("entity") != ENTITY or operation.get("values", {}).get("MatchType") != "M:0":
                continue
            values = operation["values"]
            if any(values.get(field) == "Y" for field in ORDINARY_SOURCES):
                raise error("M:0 contradicts a requested source=Y; clarify rather than silently discarding that request")
            derived = [field for field in ORDINARY_SOURCES if field not in values]
            values.update({field: "N" for field in ORDINARY_SOURCES})
            if derived:
                result["warnings"].append({"code": "M0_SOURCE_NORMALIZATION", "operationId": operation["id"],
                    "fields": derived, "message": "EO DML clears these five source flags; derived N changes are included in the complete design for review."})
        return result

    def validate_blueprint(contract, blueprint, baseline=None):
        original_validate(contract, blueprint, baseline)
        # Shape-only private calls without a package cannot validate effective
        # row conditions. Every normalize/build/validate/reconcile CLI supplies
        # the independently parsed baseline before any candidate can be emitted.
        if baseline is None:
            return
        entity = next(e for e in contract["package"]["entities"] if e["name"] == ENTITY)
        indexed = namespace["_row_index"](baseline, entity)
        try:
            for operation in blueprint["operations"]:
                key = namespace["_target_tuple"](entity, operation["targetKey"])
                validate_effective_change(operation, indexed.get(key, {}), blueprint, baseline)
        except SemanticError as exc:
            raise error(str(exc)) from exc

    namespace.update(_normalize_field_value=normalize, _validate_field_value=validate_field,
                     _normalized_blueprint=normalized_blueprint, _validate_blueprint=validate_blueprint,
                     _ce_matching_rule_semantics_installed=True)
