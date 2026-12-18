# Manage AutoPost Criteria Sets Design Gates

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
| Staged parent-first intake | Blocker |  | A create contains zero criteria; the native minimum-one-criterion requirement applies even to a disabled set | Keep the parent as a project draft, collect the remaining conditions, then create the complete definition. Do not submit an empty-child definition or invent All scope. If the parent is already saved, use the exact existing-key update/add flow. | Yes, collect missing inputs |
| Existing definition update or add criteria | Blocker | check_definition_duplicate | No exact current parent, ambiguous identity, incomplete baseline, unspecified change mode, concurrent state change, or unsupported child matching/merge contract | Use the same parent business key, merge only explicit requested changes, preserve all unrelated parent fields and existing criteria, then validate the complete desired state. Show additions/changes/retentions in the immutable preview. A new request needs fresh current-state evidence; retained structural template context alone is insufficient. Require a bounded successful pilot and independent complete read-back before claiming a target update combination verified. | No |
| Add criteria matching | Blocker | check_definition_duplicate | An addition would create a second copy of an existing child, cannot be matched unambiguously, or would overwrite an unrequested child | Match criteria by ledger/set, source, category, period and balance type, excluding priority. A requested existing tuple with the same priority is a no-op; a different priority is an explicit update of that tuple, never a new criterion. Retain other tuples and do not silently renumber. Revalidate conditional count and period/calendar scope for the merged set. If the merged desired state has no changes, report no-op without import. | No |
| Destructive or key change | Blocker |  | Rename, parent-key/chart change, child deletion/replacement or unsupported rate/selection transition is requested | Do not simulate a rename by creating another parent or treat omission as deletion. Explain the unverified operation and obtain its supported contract before mutation. Additive requests never authorize removal. | No |
| Create package | Blocker |  | Package copies another definition, imports unrelated rows, or embeds authoring-session values as reusable defaults | Build from requested values, necessary reference resolution and verified defaults. | Yes, before immutable preview |
| Unsupported combination | Blocker |  | Requested mode lacks a verified field, mapping or import contract | Explain the exact unsupported combination and collect the missing contract; do not downgrade the whole task to read-only. | No |
| Execution scope | Blocker |  | Generate, journal posting, scheduling, approval-rule changes, or dependent-object creation requested as part of saving a definition | Route those as separate explicitly scoped operations. Definition import does not execute its process. | No |
| Broad selection | Blocker |  | All ledgers/sources/categories/periods inferred from omitted input | Collect explicit scope. All ledgers posts within the submitting user data access; it is not an unrestricted privilege grant. | No |
| Specific periods | Blocker |  | All ledgers or ledger set with a period but no proven shared calendar and supported import combination | Use explicit All periods or resolve the complete selected calendar scope; do not pick one ledger arbitrarily. | No |
| Target-specific import regression | Blocker |  | The selected target contract has an unresolved repeated populated-PeriodName failure | Stop bulk submission; preserve the minimal reproduction and reconcile actual state. Require new evidence and a successful bounded pilot before resuming. Other environments require their own compatibility evidence; do not label the entire product read-only. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| check_definition_duplicate | Before create or explicitly requested update | Current exact-key identity result; complete parent/child comparison when existing state or verification requires it | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.DESIGN | step | 50 | design_enforcement | success->AP.GATE;failure->AP.RETURN_ISSUES | AP.DEFAULTS | stop | Always; apply only the source rows whose conditions hold |

## Evidence and Boundaries

UI evidence: fresh Create AutoPost Criteria Set form, saved synthetic criteria set and reopened options; Enabled initially clear, batch creator approval initially selected, Process All initially Yes, number-of-criteria conditional enablement, Actual row default and All/Actual/Encumbrance choices were observed. Numeric zero in the limited-criteria count produced GL-781529; signed date offsets persisted in a saved, reopened and exported UI case. Distinct tuples at equal priority saved; an exact duplicate tuple at a different priority was rejected with GL-781250. A ledger-set criterion with a compatible named period also saved, reopened and exported. These are UI/export results, not successful native-import claims. Before/after FSM exports confirmed exact linkage and ALL tokens. No tenant-specific choice is reusable input.

Oracle sources: [26D posting overview](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/automatic-or-manual-journal-posting.html), [26D AutoPost execution](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/how-can-i-run-the-autopost-process.html), [26D GL_AUTOMATIC_POSTING_SETS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glautomaticpostingsets-10188.html), [26D GL_AUTOMATIC_POSTING_OPTIONS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glautomaticpostingoptions-10185.html), [journal categories GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-journalcategorieslov-get.html), [REST endpoint catalog](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html). Verify latest applicable docs and actual target metadata; do not equate API version with quarterly release.

Public ADF source/category resolution was live-verified. Public ADF catalog inspection did not establish a direct criteria-set definition GET. Code-backed conclusions and their revision limits are stated below; the root cause of the native create failure remains unresolved. Definition-read coverage is owned by ora_reference_lookups.md. Some optional UI fields may be absent from the FSM package; a visible input alone never authorizes an invented CSV column.

See the [verified code and runtime evidence](ora_reference_lookups.md#evidence-and-boundaries) for the task contract and revision limits.
