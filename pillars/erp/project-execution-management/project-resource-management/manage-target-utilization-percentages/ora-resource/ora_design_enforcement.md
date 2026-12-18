# Target Utilization Design Enforcement

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TUP.DESIGN | step | 50 | design_enforcement | allowed->TUP.GATE;issues->TUP.RETURN_ISSUES | TUP.DEFAULTS | stop | Before the task's reviewed source handoff |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Field and scope | Map business intent to job override or enterprise intent, not a resource/pool target |
| 2 | Reference and numeric rules | Use correct job identity/slice and inclusive numeric range without silent rounding |
| 3 | Preservation | Preserve requested intent and unrequested values in the supplied source/carrier; do not invent a before-state |
| 4 | Workflow handoff | Let the owning core workflow validate source, bind preview/approval and execute |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Job percentage supplied | Error | | Numeric value is not finite or lies outside 0 through 100 | Correct the supplied percentage; never clamp or silently round | Input correction only |
| Enterprise percentage requested | Error | | Request tries to add an enterprise column or synthetic job row to the four-column override member | Coordinate with the implementation-options owner and preserve its other settings | No automatic fix |
| Resource or pool percentage requested | Error | | Request asks for a direct target field outside enterprise/job scope | Explain the supported scope and collect a business choice if needed; do not change HCM assignments | No automatic fix |
| Same-name current jobs | Error | resolve_target_job | Complete authoritative scope proves multiple distinct job identities for the native name and no representable unique match | Consolidate ambiguity and scope evidence; never choose the first result or add a job-set column | No automatic fix |
| Fractional target | Error | | Preparation silently rounds or imposes a CSV integer-only restriction | Preserve the exact finite native numeric value within 0 through 100; let native import enforce its own numeric semantics | No silent rounding |
| Any import | Error | | Request bypasses core.data-loader or changes the source/task/target after approval | Use the current core Task Hook and immutable-artifact workflow; no direct REST/ESS fallback | No automatic fix |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_target_job | Job override identity or same-name comparison | One distinct current job, canonical name and its effective reference pair | ora_reference_lookups.md |
