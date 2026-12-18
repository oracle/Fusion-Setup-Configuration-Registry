# Manage Revaluations Design Gates

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Evidence | Resolve required references and complete duplicate comparison. |
| 2 | Business choices | Enforce supported combinations and explicit scope choices. |
| 3 | Immutable handoff | Pass all task rules before Data Loader preview and submission. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| New definition | Blocker | check_definition_duplicate | Exact identity exists with conflicting values, complete comparison is required but unavailable, or current identity evidence is inconclusive | An existing identity blocks a new create. Report identical only after complete field and child comparison; otherwise disclose duplicate_present or inconclusive. No silent overwrite. | No |
| Staged parent-first intake | Blocker |  | Ranges are missing without an explicit supported parent-only choice, required parent facts are incomplete, or the requested parent-only mode lacks compatible evidence | Explicit supported parent-only creation may save the complete parent with zero range rows; verify that exact state and report range setup pending. Otherwise retain a draft and collect missing inputs. Never invent All-account consent. A later range addition uses the same exact saved parent key and a complete current preservation baseline. | Yes, collect missing inputs or explicit supported stage |
| Existing definition update or add ranges | Blocker | check_definition_duplicate | No exact current parent, ambiguous identity, incomplete baseline, unspecified change mode, concurrent state change, or unsupported child matching/merge contract | Use the same parent business key, merge only explicit requested changes, preserve all unrelated parent fields and existing ranges, then validate the complete desired state. Show additions/changes/retentions in the immutable preview. A new request needs fresh current-state evidence; retained structural template context alone is insufficient. Require a bounded successful pilot and independent complete read-back before claiming a target update combination verified. | No |
| Add ranges matching | Blocker | check_definition_duplicate | An addition would create a second copy of an existing child, cannot be matched unambiguously, or would overwrite an unrequested child | Normalize each range by its full parsed filter, ordered low/high/tree segments and expansion flags. Retain all current ranges; append only a genuinely new supported filter. Changing an existing filter is not an additive request and remains outside this verified append scope. If the merged desired state has no changes, report no-op without import. | No |
| Destructive or key change | Blocker |  | Rename, parent-key/chart change, child deletion/replacement or unsupported rate/selection transition is requested | Do not simulate a rename by creating another parent or treat omission as deletion. Explain the unverified operation and obtain its supported contract before mutation. Additive requests never authorize removal. | No |
| Create package | Blocker |  | Package copies another definition, imports unrelated rows, or embeds authoring-session values as reusable defaults | Build from requested values, necessary reference resolution and verified defaults. | Yes, before immutable preview |
| Unsupported combination | Blocker |  | Requested mode lacks a verified field, mapping or import contract | Explain the exact unsupported combination and collect the missing contract; do not downgrade the whole task to read-only. | No |
| Execution scope | Blocker |  | Generate, journal posting, scheduling, approval-rule changes, or a separate dependent-object creation flow requested as part of saving a definition | Route those as separate explicitly scoped operations. Normal FSM dynamic insertion of complete supplied gain/loss segment combinations is handled within the approved Revaluation import; it never authorizes a separate account-create flow. Definition import does not execute revaluation or posting. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| check_definition_duplicate | Before create or explicitly requested update | Current exact-key identity result; complete parent/child comparison when existing state or verification requires it | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RV.DESIGN | step | 50 | design_enforcement | success->RV.GATE;failure->RV.RETURN_ISSUES | RV.DEFAULTS | stop | Always; apply only the source rows whose conditions hold |

## Evidence and Boundaries

UI evidence: fresh Create Revaluation form and a saved synthetic definition re-opened in Manage Revaluations; required-field rejection, negative roll-forward error GL-781478, blank-currency display and account-filter selection were observed. Export evidence: compatible blank template plus before/after FSM package; parent/child paths and serialized fields were inspected. These observations contain no reusable tenant values.

Oracle sources: [26D Revaluation Process](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/revaluation-process.html), [26D income statement basis](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-income-statement-accounts-are-revalued.html), [26D GL_REVALUATIONS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glrevaluations-10151.html), [26D GL_REVAL_ACCOUNT_RANGES](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glrevalaccountranges-10143.html), [chart of accounts GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-chartofaccountslov-get.html), [account combinations GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-accountcombinationslov-get.html), [conversion types GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-currencyconversiontypeslov-get.html). Resolve the latest applicable documentation and actual target release at runtime; REST version 11.13.18.05 is not a quarterly release.

Public ADF GETs for chart and conversion type were live-verified. Account combinations returns dynamic segment attributes and a chart identifier. Public documentation, observed FSM behavior and the specific indexed source conclusions below support these rules. Definition-read coverage is owned by ora_reference_lookups.md. Hierarchy operators, other unverified rate modes, primary-currency revaluation, renames and destructive range edits need additional contract evidence before import.

See the [verified code and runtime evidence](ora_input_validation.md#evidence-and-boundaries) for the task contract and revision limits.
