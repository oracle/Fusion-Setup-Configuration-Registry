# SIC Design Enforcement

Evidence: ../references/source-notes.md and ../references/field-contracts.json. Scope: code maintenance within the existing EXM_SIC_CODE type. Reference reads use core.fusion-api.rest-api-client; writes use the active Run Book and core.data-loader.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Candidate preparation | Error | resolve_sic_reference_context | Missing or ambiguous full destination identity; incomplete existing code population | Refresh references and resolve the exact target | No automatic guessed values |
| Update packaging | Error |  | Target preservation or translation context unavailable | Retain existing values and source-language evidence; stop affected update | No automatic reconstruction |
| Execution handoff | Error |  | Invalid exact-task ZIP, unsupported operation, inactive Run Book, incomplete core preflight or missing required candidate approval | Complete normal core workflow; never bypass it | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_sic_reference_context | Before candidate preparation | Verified type, view, set and code identities | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIC.DESIGN | step | 50 | design_enforcement | qualified->SIC.DONE;blocked->SIC.ERROR | SIC.DEFAULTS | stop | Every candidate preparation request |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: FUN_APP_GENERIC_LOOKUP::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::LookupCode, FUN_APP_GENERIC_LOOKUP::LookupType, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::SetCode, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP::ViewApplicationId -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag -->
