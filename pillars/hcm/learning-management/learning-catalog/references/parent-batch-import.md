# Bulk CAP and Community parent operations

## Supported scope

Use the existing CAP/Community business prompts and workbook templates. Multiple
parent rows can share one native DAT and one Core session when they have the same
task, create/update operation, environment, active Run Book and exact columns.
The initial limit is 20 rows per load. Larger requests are explicitly partitioned.
Official, Topic, Category and CAP remain separate tasks. Child associations,
contributors, memberships, lifecycle and featuring chains retain their existing
routes. CAP contributor additions use the
[multi-CAP contributor adapter](../manage-catalog-administration-profiles/references/contributor-data-loader.md#multiple-caps-one-contributor-session)
after independently verified root identity: one combined child load rather than
one load per CAP. Do not silently discard dependent rows when selecting parent batches.

Blank update cells must never be used to pad a header: omitted fields remain
omitted. Description-only and visibility-only updates are separate batches.
Correct all invalid populated rows before execution, or obtain explicit user
selection of a revised request. A no-op is reported and excluded only through an
explicit revised selection. Source references remain attached to every row.

## Preparation and session integration

1. Resolve current per-row evidence through the existing owner workflow. Preserve
   the original workbook sheet/row or business row reference. No new evidence is
   inferred from successful validation of another row.
2. Plan with the owner adapter:
   - CAP creation: `cap_create_session.batch_plan(evidences, row_ids=..., fingerprint=..., config=..., run_id=...)`.
   - CAP updates: `cap_update_session.batch_plan` with the same arguments.
   - Communities: resolve the entire request through `community_parent_workflow.resolve`,
     then `community_update_session.batch_plan(proposal, provider=...)`.
   - Existing Community workbooks: `community_execution_batches.prepare` selects
     compatible batches by default, preserving sources and dependent stages.
     Its parent adapter reuses `community_workbook_workflow.parent_batches`.
3. Review the planned groups. `catalog_parent_batch.dat(plan, batch_id)` renders
   a native source in memory, not an approved artifact. If a file is required by
   Core, stage it only in the existing private temporary input location. It must
   never be saved as an execution artifact in the project. Delimiters/newlines
   unsupported by the native reader are rejected, not silently altered.
4. Start the existing public `catalog_import.py` session with that source. After
   Core captures input, use the owner's `evaluate_batch` with its current evidence:
   - CAP: supply only that group's ordered evidence and row IDs.
   - Community: supply the retained proposal and the exact group's ordered IDs.
   Every captured row is checked against the unchanged single-record validation.
   Extra/missing/changed rows and changed mappings, identities or permissions fail.
5. Send returned `ruleResults` through Core, then request its preview. Show Core's
   Markdown unchanged with a business summary listing each source row, target and
   proposed fields. Obtain approval through the same Core session. Core owns ZIP
   generation and the single upload/initiation. Do not use retired file handoffs.
6. Retain the accepted receipt and sanitized outcomes. Separate each batch's
   approval and outcome; there is no unattended cross-batch submission authority.

## Verification and partial failures

Use `catalog_parent_batch.load_summary` on actual Core `get_data_load_info`
results and the exact accepted receipt. A successful aggregate count does not
identify individual created records. Read back every record independently:

- Community: `community_parent_completion.verify_batch` reuses the owner verifier.
  Updates use their resolved identity; creates need a supported row-correlated
  generated identity. Missing correlation is `unresolved_identity`, never an
  assumed match by row order or an authorization to recreate.
- CAP updates: `cap_update_session.verify_batch` reuses `verify_readback` and checks
  the reader's environment/Run Book. It compares changed and preserved root fields.
- CAP creation: retain the existing owner create verification per row. Use
  `catalog_parent_batch.observe` to preserve outcomes if another readback fails.
  Do not claim full load attribution from a matching name alone.

Report load outcome, each record's business state and unresolved correlation
separately. The operation is not atomic. Preserve successes on partial failure.
Never resubmit an entire accepted batch automatically. Reconcile uncertain rows;
prepare only confirmed failures as a new, freshly validated and approved request,
with duplicate checks before retrying creates. No helper authorizes a retry.

## Verification boundary

Verify every requested record after loading. Report failed or unresolved rows
individually. A successful parent batch does not verify child associations,
memberships or lifecycle operations.
