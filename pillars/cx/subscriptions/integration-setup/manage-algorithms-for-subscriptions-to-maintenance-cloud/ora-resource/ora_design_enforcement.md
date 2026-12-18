# Maintenance Cloud Algorithm Design Enforcement

## Scope

These rules support local Groovy authoring and its source-resolution handoff. Follow the primary `references/ora_maintenance_program_algorithm_workflow.md` (in the Algorithms skill) for attachment preflight, source discovery, Groovy-first approval, and optional approved local XML updates. Groovy output does not require an active subscription, a published mapping, an import endpoint, or scheduled-process results. Readiness here describes the authored rules, not supplied input validity, deployed configuration, or runtime integration success.

Live export, import, mutation, publication, subscription-state verification, and transfer validation are outside this workflow. Return such requests as unsupported; do not substitute another route. Publication or access prerequisites for a proposed new alias must be reported as manual follow-up, not as a global blocker on a clearly qualified draft.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A source is used | Error | resolve_source_evidence | Alias is guessed, ambiguous, or lacks type evidence and explicit assumption | Use exposed aliases or confirmed describe evidence; keep accepted assumptions explicit | Yes, by resolving source evidence |
| A target is used | Error | validate_target_fields | Field, type, length or required enum value is unsupported | Use documented target fields and preserve PGM versus WR context and row linkage | Yes, with field evidence |
| Source values are drafted or handed off | Error | validate_source_handoff | Blanket toString conversion or target-name-derived source alias | Pass confirmed source aliases directly; convert only when the requirement or documented contract needs it | Yes, by correcting the draft or handoff |
| Groovy is drafted | Error | validate_algorithm_xml | Missing current mandatory XML or incorrect algorithm identity/version | Validate both attachments before drafting; use ProgramInterface.insert with AttributeName, AttributeValue, SourceId CoveredAssets.CoveredLevelId and AttributeContext PGM or WR | Yes, with current valid inputs |
| Local Algorithm_BO.xml update is requested | Error | validate_groovy_approval | Exact presented Groovy has not received subsequent explicit approval | Return draft first; after approval append to executable ActionExpression logic and remove blank, sample, placeholder or comment-only content; preserve unrelated XML | Yes, after exact approval |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_source_evidence | When referenced by a design rule | Current evidence and explicit unresolved decisions | ora_reference_lookups.md |
| validate_algorithm_xml | When referenced by a design rule | Current evidence and explicit unresolved decisions | ora_reference_lookups.md |
| validate_groovy_approval | When referenced by a design rule | Current evidence and explicit unresolved decisions | ora_reference_lookups.md |
| validate_source_handoff | When referenced by a design rule | Current evidence and explicit unresolved decisions | ora_reference_lookups.md |
| validate_target_fields | When referenced by a design rule | Current evidence and explicit unresolved decisions | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MNTALG.ENFORCE_DESIGN | step | 40 | design_enforcement | passed->MNTALG.CHECK_EXECUTION_CONTRACT;blocked->MNTALG.REPORT_ISSUES | MNTALG.CHECK_DEPENDENCIES | stop | Enforce source authority, target shape, direct aliases, source handoff and Groovy-first approval for optional local XML updates. |
