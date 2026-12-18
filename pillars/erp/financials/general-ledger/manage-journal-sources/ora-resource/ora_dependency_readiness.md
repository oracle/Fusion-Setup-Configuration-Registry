# Journal Sources dependency readiness

Evaluate these dependencies from the runbook-supplied FSM export, approved local language evidence and the complete current-attempt ERP BOSS preflight domains for the two choice lists. Target release is 26.10. Lookup mechanics, evidence validation and exact membership rules are owned exclusively by ora_reference_lookups.md. The invoker must fetch both domains before Task Hook validation; the local rule nodes do not implement BOSS transport. No missing related setup is created by this task.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Input and current target baseline | MJS.INPUT passes; the applicable MJS.LOOKUPS outcomes are available |
| 2 | Source and translation identity | Resolve intended operation and consistent parent identity before preparing changes |
| 3 | Choice lists and language configuration | Require all applicable resolver outputs |
| 4 | FSM execution readiness | The invoking runbook must supply its supported export/import contract, privilege evidence and verification plan before the final execution gate |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| journal_source_identity | Current target source baseline | Yes | Every request | Verify | Runbook-supplied current target FSM export | resolve_journal_source_identity | Avoid wrong-source edits and duplicate identities | Provide complete target baseline and requested operation | Resolved source identity and baseline state |
| journal_source_identity_lov | Documented Financials source identity read | Yes | Every identity check | Verify | Live Financials REST identity LoV requested by the user | find_journal_sources_identity_lov | Cross-check internal/display identity against target | Identity-only read; retain the FSM baseline for Source Key and all flags | Current source identity match and complete-read evidence |
| journal_source_override_domain | Freeze Journals domain | Yes | Value supplied, defaulted, changed or preserved in the full row | Verify | Complete current-attempt ERP BOSS GL_JE_SOURCE_OVERRIDE_CODE preflight evidence | verify_journal_source_override_code | UI choice list is task-specific | Require fresh complete category-101 domain and validated evidence digests before exact membership; no static fallback | Validated OverrideEditsFlag, matched meaning and evidence digest |
| journal_source_date_rule_domain | Accounting Date Rule domain | Yes | Value supplied, defaulted, changed or preserved in the full row | Verify | Complete current-attempt ERP BOSS GL_JE_SOURCE_ACC_DATE_RULE preflight evidence | verify_journal_source_accounting_date_rule | Validate stored accounting-date code | Require fresh complete category-101 domain and validated evidence digests before exact membership; no static fallback | Validated EffectiveDateRuleCode, matched meaning and evidence digest |
| journal_source_language | Installed/allowed translation languages | Conditional | Translation rows processed | Verify | Approved local language metadata extract | verify_journal_source_translation_language | Preserve valid translation keys and source language | Provide approved language domain | Validated Language and SourceLang |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every applicable local and live resolver passed with current evidence | Declared local/read-only REST lookups only; no create |
| Missing | Approved extract, baseline or required value absent | Stop; request the missing source |
| Ambiguous | Identity, code or context has conflicting matches | Stop; require precise identity/evidence |
| Not Applicable | Conditional dependency does not apply and baseline is preserved | No lookup/create for that dependency; record reason |
| Blocked | Contract is unresolved or wrong release/environment | Stop; repair the owning source contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJS.DEPENDENCIES | decision | 30 | resolve_dependency | satisfied->MJS.DEFAULTS;blocked->MJS.ERROR | MJS.LOOKUPS | stop | Consume the applicable resolver outcomes and classify all dependencies before defaulting. |
