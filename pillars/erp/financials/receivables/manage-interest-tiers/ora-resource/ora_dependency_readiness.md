# Manage Interest Tiers Dependency Readiness

Lookup mechanics belong only to ora_reference_lookups.md. Dependencies are unresolved task requirements, not permission to create missing related setup.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Operation and target scope | SME-IT-C1/C2 confirms create/update and portable matching; identify affected capability and immutable selectors |
| 2 | Set and lookup domains | Qualify resolver contracts and current environment applicability |
| 3 | Parent, child and translation linkage | Preserve confirmed SME parent identity and omitted existing rows; qualify translation create participation/default/propagation and runtime verification |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| set_scope | Reference data set | Conditional | SetCode requires resolution | Verify | TBD - task eligibility and environment row qualification | resolve_reference_data_set | Header EO key includes SetId; portable export uses SetCode | Supply intended set code; no set creation or substitution | TBD - safe task mapping beyond observed internal SetId resolution |
| status_domain | Header status | Conditional | Status supplied | Verify | TBD - current eligible IEX_AGING_TYPE rows | resolve_aging_status | EO list validator exists | Provide intended business status; do not assume labels map to codes | TBD - qualified Status |
| aging_domain | Header aging type | Conditional | AgingType supplied | Verify | SME-IT-C6 confirms INTTIER = Interest Tier; full enum/environment domain TBD | resolve_aging_type | General aging and Interest Tiers share service route | Keep requested Interest Tiers scope explicit | TBD - qualified AgingType |
| line_domain | Child line type | Conditional | Type supplied | Verify | TBD - accessor rows and enforcement | resolve_aging_line_type | Accessor alone does not prove accepted enum | Do not invent Type from general-aging examples | TBD - qualified Type |
| translation_language | Translation language | Conditional | Language supplied | Verify | TBD - installed and task-eligible language | resolve_translation_language | Language is a translation EO key member | Provide intended language; exact eligibility remains unresolved | TBD - task-qualified Language |
| source_language | Translation source language | Conditional | SourceLang supplied or default proposed | Verify | SME-IT-C3 confirms implementor-owned SourceLang; accepted domain/defaults TBD | resolve_translation_source_language | SME confirms SourceLang field ownership; translation participation/default/propagation remain unresolved | Block all translation mutation until C7 lifecycle confirmation; no override and no Language-to-SourceLang copy | TBD - qualified SourceLang |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Partial | Bounded create/update/identity facts are confirmed, but resolver and candidate-dependent domains remain unresolved | Qualified read-only discovery only; no related-setup create |
| Blocked | Affected capability depends on unresolved blank/DFF/Status/translation/runtime/release contract | Block that capability without relabeling supported create/update as unsupported |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IT.DEPENDENCIES | step | 30 | resolve_dependency | ready->IT.DEFAULTS;unresolved->RETURN_ISSUES | IT.LOOKUPS | stop | Named dependencies apply to selected operation |

Sources: SME-IT-C1–C7: product SME confirmed the bounded C1–C7 review with “confirm all”; unresolved clauses remain unresolved.  same-task resolver definitions; CS-AGING-AM-IMPL: AgingServiceAMImpl.java import mapping300–327; SRC-CODE-AGING-HEADER-EO: AgingBucketsEO.xml AltKey534–547; SRC-CODE-AGING-TRANSLATION-EO: AgingBucketLinesTranslationEO.xml parent/key148–165. Exact capture revisions and internal source locations are retained in the external SourceRegister.
