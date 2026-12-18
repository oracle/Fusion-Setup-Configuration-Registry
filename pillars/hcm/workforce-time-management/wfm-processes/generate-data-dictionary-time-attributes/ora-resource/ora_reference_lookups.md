# Reference lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_legislative_data_group | Specific scope is explicit or inferred from a supplied LDG name or ID | User-selected Legislative Data Group display value or current ID | GET {HCM_BASE}/legislativeDataGroupsLOV | Current LOV identity, display value, and ID | Match the supplied exact display value or ID to exactly one current entry; if both are supplied, require the same entry. Ask for selection only when the specific value is missing or ambiguous | submit.argument4.value: resolved Legislative Data Group ID serialized as a string; display.attribute4.value: resolved Legislative Data Group ID | Block preview and request a unique valid selection; never fall back to All LDGs |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Scope defaults to all or the user chooses All LDGs | Do not run the lookup. Set display.attribute4.value to null; retain submit.argument4 with paramType STRING and JSON value null. |
| Specific scope is explicit or inferred | Resolve the supplied exact name or ID against the current LOV before preview. Ask for a value only if missing, or correction if invalid or ambiguous; never fall back to All LDGs. |

## Value Set Resolution Delegation

Source: developer routing directive, 5 November 2026.

| Situation | What Happens |
|---|---|
| A selected task step requires Value Set definition or allowed-value resolution | Delegate resolution to hcm.workforce-time-management.time-and-labor-common.manage-value-sets at pillars/hcm/workforce-time-management/time-and-labor-common/manage-value-sets/SKILL.md. The consuming task must not invoke the underlying core Value Set provider directly |
| The delegated resolution is prepared | Supply the exact source-backed ValueSetCode, requested read-only resolution scope and active target environment. Follow the common task's identifier resolution, supported operations, prerequisites and error handling; retain returned identity and evidence without deriving resource IDs from codes |
| Resolution is absent, ambiguous, unsupported or unavailable | Stop the dependent step and report the unresolved Value Set and safe next action. Do not invent a code, call a core provider or REST endpoint as a fallback, or create or change a Value Set to satisfy the dependency |
| No Value Set resolution is required, or a task has a distinct documented time-attribute data-source or ValuesList lookup | Do not add a generic Value Set prerequisite. Preserve the task-specific lookup and value mapping; do not redirect a time-attribute LOV merely because its metadata includes ValueSetId or ValueSetCode. Existing release, capability, execution-route and approval gates remain binding; this delegation does not enable a missing route or authorize a write |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TDL.DDTA.RESOLVE_LDG | decision | 30 | reference_lookup | resolved->TDL.DDTA.ESS_PREVIEW;all-ldgs->TDL.DDTA.ESS_PREVIEW;unresolved->RETURN_ISSUES | TDL.DDTA.APPLY_DEFAULT | stop | LDG scope has been defaulted or supplied |
