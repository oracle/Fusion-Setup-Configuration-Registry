# Benefit Reporting Groups Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Enforce program or plan choice | Require exactly one ProgramName or PlanName per reportingGroupForProgramsOrPlans row and confirm the derived CompensationObjectType. |
| 2 | Preserve effective dates and child scope | Keep every supplied child in its correct parent record, apply the notice-and-proceed Create end-date rule in ora_defaulting_rules.md and default only omitted Update or Correction EffectiveEndDate to 4712/12/31, and derive effectiveOf from that row's operation and effective date. |
| 3 | Confirm reference status | Require successful validation of each supplied reference before a live load; a 403 is an unverified result, not a value mismatch. |
| 4 | Confirm execution route | Use only the selected HDL contract and core.data-loader approval workflow for a mutation. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any child collection is supplied | Blocker | | A child row would be omitted, moved to another parent, or flattened incorrectly | Preserve the input tree and confirm its HDL section in current metadata | Yes, before artifact construction |
| reportingGroupForProgramsOrPlans is supplied | Blocker | | The row contains both PlanName and ProgramName, neither is supplied, or CompensationObjectType conflicts with the derived PLN or PGM value | Correct the association to one supplied reference and use the matching derived type | Yes, before artifact construction |
| A date-effective child row is supplied | Blocker | | effectiveOf cannot be derived from that row's operation and required effective date, contains a date component other than valid YYYY-MM-DD, or an End date operation omits EffectiveEndDate | Supply the required date and operation, serialize effectiveOf dates as YYYY-MM-DD, and inspect the final DAT; for Create ignore supplied EffectiveEndDate, notify, and proceed with end of time under ora_defaulting_rules.md; for Update or Correction default only an omitted EffectiveEndDate to 4712/12/31 | Yes, before artifact construction |
| Any included section | Blocker | | Its effectiveOf availability is unconfirmed, or effectiveOf appears on a section that does not expose it | Confirm the current per-section contract before derivation and omit effectiveOf from unsupported sections | Yes, before artifact construction |
| Any supplied reference is unverified_forbidden | Blocker for load | | A live load would proceed with a reference that was not verified | Resolve access or use another approved authoritative check; retain the field-level 403 result | Yes, after verification |
| Mutation is requested | Blocker at its declared loader stage | | Current HDL metadata or active Run Book is missing before handoff, or immutable artifact or loader approval is missing at submission | Complete recommendations and warning acknowledgment before handoff, then complete the declared loader preview and separate approval workflow | Yes, before the applicable stage |

## Best Practices

| Best Practise | Applies when | Recommendation | User Decision | Resume Behavior |
|---|---|---|---|---|
| Name should be unique in user input and the application | Create, or edit explicitly changes ReportingGroupName | Suggest a unique name only from user-provided or confirmed naming context; use check_reporting_group_name_uniqueness for application evidence | Apply, Keep as configured, or Skip | Record the displayed recommendation and selected decision. Apply changes only exact proposed values shown to the user and rechecks them. Keep as configured and Skip retain submitted values and allow a displayed warning to be accepted before loader preview. |

## Recommendation Presentation Contract

| Required Display Item | Presentation Rule |
|---|---|
| Affected configuration | Identify each affected reporting group and field path or input row; state create or explicit name edit. |
| Current state | Show the submitted ReportingGroupName and input duplicate evidence, application duplicate evidence, or unverified status separately. |
| Why the recommendation is shown | Explain the duplicate or inability to verify uniqueness and its practical effect; do not claim an unavailable lookup succeeded. |
| Resolved context | Show selected environment, operation, confirmed edit-identity exclusion, comparison scope, resolver status, and evidence freshness; mark unresolved context explicitly. |
| Exact recommended changes | Show each exact current-to-proposed ReportingGroupName change. Do not invent naming patterns or business values; if context cannot supply an exact proposal, request one and leave Apply pending while keeping Keep as configured and Skip available. |
| No change has been made | Display this statement before asking for the decision; recommendations never modify input automatically. |
| Three decision choices | Display Apply, Keep as configured, and Skip together. Explain that Apply changes only the displayed proposal and revalidates it, while the other two preserve submitted values and require acknowledgment of any final warning. |

## Decision and Resume Rules

| Situation | What Happens |
|---|---|
| Uniqueness passes or rule does not apply | Record unique or not applicable and continue without a recommendation. |
| Duplicate or unverified uniqueness | Present the complete contract before accepting a decision, including when the application lookup fails. This best-practice failure does not block the load after an explicit decision and acknowledgment of final warning evidence. It does not waive independent mandatory checks. |
| Apply | Record the displayed proposal and decision, then change only those exact values. Revalidate field constraints, the full final input, and application uniqueness. Never silently generate another name or alter unrelated fields. |
| Keep as configured or Skip | Record the decision and retain submitted values. Both continue through final-warning acknowledgment before Core Data Loader preview. |
| Final warning | Present remaining duplicate or unverified evidence for final values, including unsuccessful Apply rechecks. Await explicit acceptance unless that exact final evidence was already displayed and acknowledged; do not infer acceptance merely from a decision label. |
| Durable decision evidence | In the existing task project record, retain the displayed recommendation, exact proposed and selected values, decision, affected row paths, environment, operation, confirmed identity context, sanitized lookup evidence/status and freshness, and acknowledged final-warning fingerprint. Do not persist sensitive configuration or protected identifiers; use safe references or fingerprints. |
| Resume | Compare final values, environment, operation, identity context, input comparison set, proposal, and refreshed lookup evidence with the recorded fingerprints. Reuse a decision only for its unchanged scope; show a fresh warning only when final evidence has not already been acknowledged. Changed proposal requires a new decision; changed warning evidence requires new acknowledgment. |
| Loader handoff | Complete recommendations, Apply revalidation, and final-warning acknowledgment before Core Data Loader handoff or preview. Pass final values and decision evidence through the existing HDL route. The loader owns its separate artifact preview and approval; best-practice acceptance is never load approval. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_RPTG.ENFORCE_DESIGN | decision | 105 | design_enforcement | compliant->BEN_RPTG.EVALUATE;blocked->BEN_RPTG.HANDLE_ISSUE | BEN_RPTG.LOOKUP_NAME | stop | Enforce one program or plan per association, derived CompensationObjectType and effectiveOf, and preserved child rows; block mandatory unresolved references or missing metadata or Run Book; name uniqueness remains advisory and loader approval is obtained separately after handoff |
| BEN_RPTG.PRESENT_RECOMMENDATION | decision | 111 | design_enforcement | required->BEN_RPTG.DECIDE_RECOMMENDATION;clear->BEN_RPTG.FINAL_WARNING | BEN_RPTG.EVALUATE | stop | For applicable duplicate or unverified names present every Recommendation Presentation Contract item; reuse only unchanged recorded decisions and evidence on resume |
| BEN_RPTG.DECIDE_RECOMMENDATION | decision | 112 | design_enforcement | apply->BEN_RPTG.REVALIDATE_APPLY;keep->BEN_RPTG.FINAL_WARNING;skip->BEN_RPTG.FINAL_WARNING | BEN_RPTG.PRESENT_RECOMMENDATION | stop | Await and record Apply, Keep as configured, or Skip against the exact displayed proposal; Apply requires concrete shown values and changes only them; Keep and Skip retain submitted values |
| BEN_RPTG.FINAL_WARNING | decision | 115 | design_enforcement | warning->BEN_RPTG.ACKNOWLEDGE_WARNING;acknowledged->BEN_RPTG.RETURN_RESULT;clear->BEN_RPTG.RETURN_RESULT | BEN_RPTG.PRESENT_RECOMMENDATION | stop | Compare final evidence with acknowledged fingerprint; display a fresh warning only for unacknowledged duplicate or unverified evidence; prior unchanged acknowledgment and clear evidence proceed |
