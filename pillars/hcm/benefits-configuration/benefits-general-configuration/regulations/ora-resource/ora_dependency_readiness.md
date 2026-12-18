# Benefit Regulations Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Active Run Book | Confirm an active project Run Book before a data-changing action |
| 2 | Current HDL sample | Retrieve the current `benefitRegulations` sample and confirm effectiveOf availability and operation support for each included section |
| 3 | User-key validation and effective-date context | Validate whether the parent record satisfies the user key under ora_input_validation.md, confirm supplied or defaulted EffectiveStartDate and derived `effectiveOf`; require resolve_regulation_identity under ora_reference_lookups.md as of that start date before artifact preparation |
| 4 | Data Loader preflight | Validate the immutable DAT or ZIP with `core.data-loader` |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| active_runbook | Active Run Book | Yes | Any mutation | Verify | Project Run Book state | | Binds the load to its implementation task | Select and activate the Run Book | Run Book context |
| current_hdl_sample | Current HDL sample | Yes | Before derivation or any mutation | Verify | `core.data-loader` sample retrieval | | Establishes supported headers, actions, keys, and each included section's field and operation contract | Retrieve and review per-section metadata; stop on missing or ambiguous effectiveOf availability | Sample reference, version, and per-section contract |
| resolved_effective_context | Validated user key and date-effective context | Yes | Changed parent regulation rows on Update, Correction, End date, Delete (ZAP) | Verify | Validated request and current sample | | Ensures the intended record and operation date context | Validate whether the parent record satisfies the user key under ora_input_validation.md; provide supplied or defaulted EffectiveStartDate and derived `effectiveOf`; require exact RegulationId identity resolution when supplied, otherwise exact Name identity resolution under ora_reference_lookups.md at that start date | User-key validation evidence, resolved EffectiveStartDate, derived value |
| validated_hdl_artifact | Immutable HDL artifact | Yes | Any mutation | Verify | `core.data-loader` preflight | | Prevents a changed or malformed submission | Preflight the final archive | Artifact checksum and path |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BEN_REG.CHECK_READINESS | decision | 30 | resolve_dependency | ready->BEN_REG.RESOLVE_IDENTITY;missing->BEN_REG.HANDLE_ISSUE | BEN_REG.APPLY_DEFAULTS | stop | Verify Run Book, current sample, applicable parent identity inputs and resolved date-effective context; skip regulatoryBodies and translations row identity checks under ora_input_validation.md; child-only requests need no parent identity lookup |
