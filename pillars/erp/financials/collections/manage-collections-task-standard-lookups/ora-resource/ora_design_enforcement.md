# Design enforcement

Sources: ../references/lookup-contract.md, ../references/apps-common-workflow.md, ../references/fsm-import-workflow.md and ../references/fsm-package-contract.md.

## Design Rules

| Rule | Required Lookup | When Required | Values Needed | What Happens |
|---|---|---|---|---|
| Scope and protection | collections_lookup_scope | Every request | Current consumer, module and allowed customization | Reject System parents; preserve seeded lifecycle statuses |
| Identity and preservation | collections_lookup_code | Every create/update | Complete baseline or qualified absence, set and allowed field deltas | Reject duplicate create, missing/no-op update, protected fields and reversed dates |
| Extensible rules | collections_lookup_code | Extensible parent | Positive predefined provenance and field-specific rules | No tag changes; restrict predefined updates to Meaning/Description; no inferred non-predefined status |
| FSM package boundary |  | Explicit import | Exact template, baseline, source-backed fields and active project/Task Hook | No invented parent rows, unrelated entity changes, automatic replay or unsupported blank/default effects |
| Whole-batch safety |  | Bulk or mixed | Every row fully resolved and validated | Stop whole preview if any row fails; no transactional rollback claim |

## Design Lookup Requirements

| Resolver | When Required | Values Needed |
|---|---|---|
| collections_lookup_scope | Every request | Qualified scope and protection |
| collections_lookup_code | Every create/update | Qualified absence or current baseline and set |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TSL_DESIGN | step | 5 | design_enforcement | success->TSL_REVIEW_READY;failure->TSL_RETURN_ISSUES | TSL_DEFAULTS | stop | Every request |
