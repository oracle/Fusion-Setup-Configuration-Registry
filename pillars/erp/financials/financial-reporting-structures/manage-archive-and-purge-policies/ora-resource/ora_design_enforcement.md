# Retention and Import Design Review

Evaluate the complete final policy set before submission. For an archive-only
update, all existing detail durations remain part of that evaluation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.DESIGN | decision | 20 | design_enforcement | compliant->AP.SUCCESS;blocked->AP.ERROR | AP.DEFAULT | stop | Every parent-retention or ledger/BSV override request after input, ledger and defaulting checks pass |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Final parent is evaluated | Blocker | | Parent RetentionYears is less than TransactionRetentionYears | Require purge >= archive on the same parent; equality is valid. Identify the violating parent and both values. | No automatic duration changes |
| Detail is evaluated | Blocker | | Detail BusinessObjectCode matches zero or multiple parents | Require exactly one parent by BusinessObjectCode. | No automatic parent selection |
| Final associated details are evaluated | Blocker | | Any retained or proposed detail RetentionYears is less than the final parent TransactionRetentionYears | Validate all ledger and BSV rows, including unchanged rows, against the proposed archive value; equality is valid. Report every violating file/row/scope and value. | No automatic duration changes |
| BSV purge differs from broader purge | Allowed | | | A BSV purge may be shorter or longer than ledger or BO purge, provided it meets the parent archive minimum. | Preserve requested duration |
| Supplied organizational requirement is evaluated | Blocker | | Proposal contradicts that requirement | Resolve the conflict with the requirement owner before handoff. | No automatic reduction |

The input resource owns the 1-through-100 whole-year range, identities and
uniqueness. Apply the new-ledger-row default before comparing final durations.

## Staged Retention Imports

FSM purge validation can compare incoming RetentionYears with the archive
duration already stored in the target, even when the same package supplies a
lower TransactionRetentionYears. A package whose final values satisfy
purge >= archive can therefore fail when imported together. Do not assume that
parent processing or CSV/member order makes the new archive value available
to purge validation in that import.

When an archive reduction is requested and any requested BO, ledger or BSV
purge value is below the current target TransactionRetentionYears, use separate
imports in this order. Also honor an explicitly requested staged sequence.
Validate the intended final state first, then validate each intermediate state.

1. Change only ORA_ARCHIVE_AND_PURGE_POLICY.csv.TransactionRetentionYears.
   Preserve the current parent RetentionYears, complete detail CSV bytes and
   metadata. Require all current purge values to satisfy this stage's archive
   duration. Skip submission if the requested archive value is already verified.
2. After stage 1 succeeds and a fresh same-target export confirms its archive
   value and preserved rows, prepare requested ledger/BSV additions, retention
   updates and explicit deletions in ORA_ARCHIVE_AND_PURGE_POLICY_DETAIL.csv.
   Reconcile the complete override set and preserve parent CSV bytes. Apply
   declared missing-ledger defaults for requested BSV additions using the final
   requested BO purge value. Enforce retained-row deletion protection at this
   stage. Do not add overrides merely to align existing durations. Skip this
   stage only when its reconciled add/update/remove change sets are all empty.
3. After the override stage succeeds and its complete result is verified by a
   fresh same-target export, change only the requested BO RetentionYears in
   ORA_ARCHIVE_AND_PURGE_POLICY.csv. Preserve TransactionRetentionYears and
   complete detail CSV bytes. If there is no override stage, proceed from the
   verified archive stage. Skip submission if BO purge is already verified.

Each stage reuses the existing export, validation and core.data-loader route
with its own immutable candidate and approval preview. Do not reuse approval
for another candidate. Build the next stage from the verified current export,
checking exact identities and values against the preceding approved result;
reconcile unexpected differences before proceeding. Stop on a failed, partial,
in-progress or unverified stage. A user-reported success does not replace the
current export needed for complete-set preservation. After the last import,
verify the requested final parent values and the complete override set.

For recovery after a combined import fails, inspect its row errors and export
actual state before selecting remaining stages. Do not assume all changes
rolled back or automatically resubmit the failed package. Preserve completed
changes and prepare only the remaining requested updates for review.

This rule does not prohibit combined imports whose purge values do not depend
on lowering the current archive duration. It does not prescribe safe ordering
for archive increases; validate those intermediate states separately.

## Complete Detail Set and Deletion Protection

| Situation | What Happens |
|---|---|
| Detail import is proposed | Before import, compare the proposed ORA_ARCHIVE_AND_PURGE_POLICY_DETAIL.csv with a current target export for every BusinessObjectCode included in the import. Compare the complete set for each included BO, not only the requested ledger or BSV. A nonempty partial detail import can remove omitted overrides; do not treat it as an additive patch. |
| Deletion impact is calculated | Identify target rows missing from the proposed file by the full tuple BusinessObjectCode + LedgerName + BalancingSegmentValue + LegalEntityIdentifier. Treat every missing target tuple as a proposed deletion, including rows for other ledgers under the same BO. A changed LE identifier makes the old tuple missing and the new tuple added; business-scope matching must not hide that deletion. |
| Missing target rows are found | Retain the complete target rows unless their removal is explicitly requested. Reconcile again after retaining them; require the missing tuple set to equal the explicitly selected removal set. Preview all removals and use the declared native FSM deletion workflow below with the owning loader's approval. |
| Current target export is unavailable | Report deletion impact as unverified and stop before import. A sample, another target's export, an incomplete export or an obsolete baseline cannot establish the current target override set. |
| Candidate is prepared | Preview added, updated and removed full tuples, including affected ledgers outside the requested ledger. Block every removal without explicit intent and the owning workflow's approval. |
| Any row fails validation | Stop the complete package. Do not discard the invalid row and submit the remainder. |
| Empty/header-only detail file is proposed | Do not interpret it as a supported delete-all instruction; the reviewed cleanup branch requires incoming detail data. |
| Archive-only update | Preserve complete detail CSV bytes, parent purge, unrelated fields and native metadata. Evaluate every retained child's duration against the new archive value. |
| Complete reconciled parent/detail set has no additions, updates or deletions | Return NO_OP and do not import. Any requested removal prevents a deletion-only candidate from being classified as no-op. |
| Baseline drift is detected | Rebuild the candidate and approval preview; do not submit the superseded artifact. |

## Explicit Override Deletion Through FSM

| Situation | Required Handling |
|---|---|
| Ledger-wide deletion requested | Build the requested removal set from every current target row with the selected BO and exact ledger name, including its -99 ledger row and all BSV/LE rows. Omit that complete set; leave no BSV/LE row for the deleted ledger scope. FSM does not invoke the UI ledger cascade, so removing only the ledger-level row is insufficient. |
| Single-BSV deletion requested | Omit the selected exported BO + ledger + BSV + LE tuple only. Keep its ledger-level row and every unrelated detail. Do not infer blank LE when the target row has an identifier. |
| No target override matches | That deletion operation is NO_OP. If the complete combined request also has no additions, updates or removals, stop without importing. |
| Construct final package | Use the complete fresh same-target export minus the explicit removal set, plus any separately requested changes. Preserve native members, headers, metadata, parent values and all unrelated rows. Deletion-only work preserves parent CSV bytes. Do not encode deletion with a blank retention, extra action column or synthetic detail row. |
| Cleanup activation for each affected BO | Require at least one valid incoming detail row for each BO whose target rows will be removed. Cleanup parents are registered from incoming detail rows, not from the parent policy CSV. A retained row of another ledger under the same BO is sufficient. A row for another BO is not. |
| Last override set would be removed | Stop with an unsupported empty-set deletion result for that BO. A missing, empty or header-only detail file does not activate this cleanup path. Do not manufacture an anchor/sentinel row or alter metadata to force deletion. |
| Validate survivors | Apply the existing uniqueness, native-field, parent-match, whole-year range and purge-versus-archive rules to the complete final surviving set. A removed row needs no replacement duration and must not be recreated by BSV-creation defaults. Retained identity rows must pass lookup/input checks; invalid rows can be discarded by the service before cleanup-key registration. |
| Submission | Pass the complete immutable native ZIP to core.data-loader in FSM mode. Display its final preview and obtain later contextual approval for this exact candidate through the existing load-session workflow. |
| Verify result | Inspect object/row errors and export the actual target state through the existing supported read-back workflow. Compare against the approved final set: requested tuples absent, all retained tuples and values preserved, parent retentions unchanged unless separately requested. A successful receipt alone is not verification. |

## Handoff and Verification

| Situation | What Happens |
|---|---|
| Validation finishes | Return applicable results through the existing task graph. AP.SUCCESS does not initiate or approve a load. |
| Package is ready for submission | Parent retention updates and ledger/BSV override additions, purge-retention updates or explicit supported deletions all reuse shared validators and core.data-loader in FSM mode. Each import, including each required retention stage, has its own immutable complete-package preview and approval. |
| Import finishes | Inspect row/object results and verify actual parent values plus the complete override set through the supported read-back workflow. Reconcile requested changes and preserved records. |
| Only a process receipt is available | Do not claim actual policy values or completed verification. Report the unverified result. |

Source basis: reviewed ArchivePurgeSetupServiceAMImpl commits parent changes
before detail processing, registers incoming child keys, removes omitted
children for included BOs, and commits details separately. These facts motivate
complete-set preservation and partial-result handling; see ora_error_handling.md.

Deletion source verification: FPHDEV ADE view mtadachi_extension, label
FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261129.1200.S, reviewed 2026-12-03.
ArchivePurgeSetupServiceAMImpl.importData lines 607-641 registers the BO and
four-field child keys and gates cleanup on incoming detail data; cleanLedgerDetails
lines 701-747 removes omitted keys. MigrationCleanup.buildSqlFragment lines
226-257 and 282-299 restricts cleanup to registered BOs and absent child tuples.
The importer does not call the helper's null-child delete-all facility. Cleanup
runs before detail readXML; some row errors are collected while processing
continues, and parent/detail commits are separate. Failed imports require actual
state reconciliation before a separately reviewed recovery, not an automatic retry.
