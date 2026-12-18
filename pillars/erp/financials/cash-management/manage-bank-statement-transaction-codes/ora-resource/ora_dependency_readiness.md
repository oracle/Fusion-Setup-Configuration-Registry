# Bank Statement Transaction Code Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact target evidence | Active workflow supplies a fresh task export and template for the selected environment/release |
| 2 | Request identity | Create requires absence of the exact TrxCode; update requires one exact target |
| 3 | Applicable reference evidence | Use only the named reference contracts before proceeding |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| BTCC-SOURCE | Fresh exact-task baseline | Yes | Every candidate | Verify | Task-level export supplied by the active shared export workflow | | Needed for matching, conflict checks and preservation | Refresh mismatched or stale evidence | Exact TrxCode rows and package identity |
| RESOLVER-DOMAIN | ISO domain verification | Conditional | New or changed Domain | Verify | Pinned CE_DOMAIN seed codes and meanings in the bundled descriptor | resolve_iso_domain | Offline snapshot membership is the selected reference policy; Fusion validates deployed eligibility | Choose a listed value or obtain an evidence-backed snapshot update | Canonical Domain code |
| RESOLVER-FAMILY | ISO family verification | Conditional | New or changed Family | Verify | Pinned CE_FAMILY seed codes and meanings in the bundled descriptor | resolve_iso_family | Offline snapshot membership is the selected reference policy; Fusion validates deployed eligibility | Choose a listed value or obtain an evidence-backed snapshot update | Canonical Family code |
| RESOLVER-SUBFAMILY | ISO subfamily verification | Conditional | New or changed SubFamily | Verify | Pinned CE_SUBFAMILY seed codes and meanings in the bundled descriptor | resolve_iso_subfamily | Offline snapshot membership is the selected reference policy; Fusion validates deployed eligibility | Choose a listed value or obtain an evidence-backed snapshot update | Canonical SubFamily code |

No bank, account, BU, reference set, accounting combination or DFF prerequisite is established by this package. Do not invent one or create unrelated master data. The UI AM's statement-line/parsing/creation-rule usages constrain UI deletion; they are not CSV child entities. Sources: SRC-CODE-AM, SRC-UI-PAGE, SRC-PRIMARY-EO, SRC-SERVICE-VO and the exact package metadata.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact source and applicable evidence exist | Continue to task-local defaults and design checks; no mutation |
| Missing | Target or required evidence is absent | Ask a bounded question or refresh through the selected workflow; do not invent a resolver |
| Blocked | A required reference contract is unresolved | Stop before candidate generation; no implicit prerequisite creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BTCC.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | satisfied->BTCC.APPLY_DEFAULTS;missing->RETURN_ISSUES;blocked->RETURN_ISSUES | BTCC.CHECK_REFERENCES | stop | Evaluate only this request's source and applicable prerequisites |
