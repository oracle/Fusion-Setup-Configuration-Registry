# Manage AutoPost Criteria Sets Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task/project and schema | Confirm generated task identity and approved structural baseline. |
| 2 | Target references | Resolve only required references using the named lookup contracts. |
| 3 | Definition identity | Establish no-op, conflict or absence before preview. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| AP_LEDGER | Ledger/calendar | Conditional | Specific ledger | Lookup | Target public ADF | resolve_posting_ledger | Calendar scopes specific periods | Supply chosen ledger; All requires explicit business scope | Ledger and calendar |
| AP_SOURCE | Journal source | Conditional | Specific source | Lookup | Target public ADF | resolve_journal_source | Display name may differ from key | Supply exact source or explicit All | Source key/display |
| AP_CATEGORY | Journal category | Conditional | Specific category | Lookup | Target public ADF | resolve_journal_category | Correct category key | Supply exact category or explicit All | Category key/display |
| AP_PERIOD | Accounting period | Conditional | Specific period | Verify | Target public ADF | resolve_posting_period | Calendar disambiguation | Supply exact period and ledger/calendar | Validated period |
| AP_IDENTITY | Current criteria-set state | Yes | Create/update/verification | Verify | Current definition-read evidence per the named lookup contract | check_definition_duplicate | Global name and child conflicts | Resolve current exact-name state | Parent and child comparison |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence matches exactly | Read only; no create |
| Lookup | Reference supplied but unresolved | Named GET or authorized baseline comparison only |
| Blocked | Missing, ambiguous or incomplete evidence | Stop dependent work |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.DEPENDENCIES | step | 30 | resolve_dependency | success->AP.DEFAULTS;failure->AP.RETURN_ISSUES | AP.LOOKUPS | stop | Always; apply only the source rows whose conditions hold |

## Evidence and Boundaries

UI evidence: fresh Create AutoPost Criteria Set form, saved synthetic criteria set and reopened options; Enabled initially clear, batch creator approval initially selected, Process All initially Yes, number-of-criteria conditional enablement, Actual row default and All/Actual/Encumbrance choices were observed. Numeric zero in the limited-criteria count produced GL-781529; signed date offsets persisted in a saved, reopened and exported UI case. Distinct tuples at equal priority saved; an exact duplicate tuple at a different priority was rejected with GL-781250. A ledger-set criterion with a compatible named period also saved, reopened and exported. These are UI/export results, not successful native-import claims. Before/after FSM exports confirmed exact linkage and ALL tokens. No tenant-specific choice is reusable input.

Oracle sources: [26D posting overview](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/automatic-or-manual-journal-posting.html), [26D AutoPost execution](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/how-can-i-run-the-autopost-process.html), [26D GL_AUTOMATIC_POSTING_SETS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glautomaticpostingsets-10188.html), [26D GL_AUTOMATIC_POSTING_OPTIONS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glautomaticpostingoptions-10185.html), [journal categories GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-journalcategorieslov-get.html), [REST endpoint catalog](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html). Verify latest applicable docs and actual target metadata; do not equate API version with quarterly release.

Public ADF source/category resolution was live-verified. Public ADF catalog inspection did not establish a direct criteria-set definition GET. Code-backed conclusions and their revision limits are stated below; the root cause of the native create failure remains unresolved. Definition-read coverage is owned by ora_reference_lookups.md. Some optional UI fields may be absent from the FSM package; a visible input alone never authorizes an invented CSV column.

See the [verified code and runtime evidence](ora_reference_lookups.md#evidence-and-boundaries) for the task contract and revision limits.
