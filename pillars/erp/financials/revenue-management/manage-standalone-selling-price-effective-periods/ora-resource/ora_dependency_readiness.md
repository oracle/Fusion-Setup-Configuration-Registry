# Effective period dependency readiness

The Run Book owns cross-task sequence. Periods precede contracts and SSP calculation/upload; those downstream activities are not prerequisites to creating a period.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SSP_EFF_PRD.FLEX | Deployed flexfield configuration | Conditional | DFF values supplied or context changes | Lookup | Fusion deployment | resolve_ssp_eff_prd_flex_configuration | Static writable columns do not prove accepted deployed values | Resolve exact context and segment rules before applicable execution | validated context and segment values |
| SSP_EFF_PRD.LANG | Installed translation language/provenance | Conditional | translation creation or language/provenance change | Lookup | Fusion language configuration | verify_ssp_eff_prd_translation_language | Length and export samples do not establish allowed values | Provide verified language/provenance; do not default SourceLang to Language | verified language/provenance |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SSP_EFF_PRD.DEPENDENCIES | step | 30 | resolve_dependency | success->SSP_EFF_PRD.DEFAULTS;failure->SSP_EFF_PRD.RETURN_ISSUES | SSP_EFF_PRD.LOOKUPS | stop | always |
