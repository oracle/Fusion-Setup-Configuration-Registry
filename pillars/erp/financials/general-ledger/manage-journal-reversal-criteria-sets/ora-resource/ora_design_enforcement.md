# Journal Reversal Criteria Sets Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and references | Require complete current authoritative resolver evidence |
| 2 | Desired state | Preserve unrequested baseline values and all child associations; compare requested effective business changes |
| 3 | Execution scope | Separate definition validation from import approval, ledger assignment, reversal and posting |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create/update/check identity | Error | resolve_criteria_set | Create collision, missing update, multiple exact matches or incomplete current state | Stop; distinguish missing data from failed retrieval | No automatic rename or clone |
| Requested categories | Error | resolve_journal_category_key | Unknown/conflicting key/name, duplicate parent/category or incomplete native-key evidence | Resolve one exact existing target category | No inferred key or implicit category create |
| Update | Error | | No fresh complete exact-parent and all-child baseline, a prepared inventory missing saved children, a clear outside the qualified input contract, omitted business columns, alternative null encodings, rename, key reassignment or destructive child edit | Merge only approved edits into the complete current baseline and retain unrelated business/DFF values. Explicit qualified blank-cell changes must not be replaced by baseline values. Observed retention of an omitted child does not authorize sparse updates or deletion | No blanket defaults, deletion or repair |
| Final prepared child state | Error | | Period/date or N/R/P-derived flag inconsistency remains after defaults; new defaults were not lookup-validated | Run final input/dependency checks before task success | No choosing precedence for conflicting inputs |
| No-change request | Information | | None when complete baseline and desired effective business values agree | Return no_change and skip Data Loader; do not treat audit history as business differences | No import needed |
| Move/Merge; Move/Merge Reversal | Error | | Request changes period/automatic option beyond the native UI-supported envelope without separately verified FSM support | Preserve native period/automatic-option restriction; UI evidence alone is not an importer guarantee | No bypass of the restriction |
| SecurityFlag | Error | | Enabling security or changing nondefault policy without a verified supported operation | Initial intake supports native create default and update preservation | No invented policy/privilege mapping |
| Explicit ledger assignment or average-balance usage | Error | | Missing owning-task ledger context for assignment/use validation | Route to Specify Ledger Options and assess each intended ledger; do not demand ledger identity for standalone definition | No implicit assignment |
| Definition task | Error | | Request attempts AutoReverse execution, journal generation, posting, or deletion through this definition flow | Route those actions to their own supported workflows. Assigned-set deletion is natively blocked | No additional operational side effects |
| Reference package | Error | | Candidate includes unrelated source parents, copied audit history, extra identifiers or incompatible native metadata | Use a fresh scoped compatible native package through normal tooling | No direct replay of the populated authoring ZIP |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_criteria_set | Identity, create collision, update/no-change and verification | Complete current parent/children and exact identity | ora_reference_lookups.md |
| resolve_journal_category_key | Category selection and child identity | Native key, internal identity, displayed Category | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JRC.DESIGN | decision | 50 | design_enforcement | valid->JRC.RESULT;invalid->JRC.RETURN_ISSUES | JRC.DEFAULTS | stop | Validate the full desired business state. Task validation success never depends on a later load approval or completed import |
