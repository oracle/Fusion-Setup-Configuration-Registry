# Workbook acceptance and deployment authorization

Part of the [shared SRC skill](../../SKILL.md). The assisted flow obtains
acceptance of the saved spreadsheet and then authorization to deploy the exact
ZIP to the selected target. Local-only review requests remain local-only.

## Confirm scope at intake

Present the [task requirements checklist](../task-requirements.md), configured
environment name and origin, exact workflow and full replacement notice. Record
the intended workflow and target. Tell the consumer that applying the ZIP replaces
the entire existing rule set for that workflow, including any omitted rules.

## Prepare and verify within the session

The customer imports the supplied JSON and saves the working copy in Excel.
Verify the saved file through `review-manual-workbook`. Keep that workbook
available for Excel ZIP generation after acceptance. Ask the user to confirm
the selected role or configuration privileges and required BOSS policies at
exact ZIP deployment approval.

Keep technical checks in this session. Hand off and link the workbook as soon as
saved-workbook verification passes; do not delay the review for sign-in or missing live
checks. Authentication and remaining target/contract checks may finish after
acceptance under the declared route. Finish the applicable technical prerequisites
before deployment.

## Spreadsheet acceptance

Verify saved policy cells, template identity, macro payload
presence and unchanged workbook/candidate hashes before review. Run
`policy_workflow.py review-manual-workbook` to verify the saved copy and prepare the review handoff. Display the
returned `customerInstructions` in the review message, link the exact saved
workbook, and summarize the rules, limits, recipients and sequence. Name the
workflow and target from intake. The instructions ask the customer to switch to
the verified workbook in desktop Excel if it is already open, or open the linked
file read-only, check the rules without changing the workbook, and reply with
acceptance or the changes they need.

End the turn for that answer. An affirmative response accepts the exact reviewed
workbook. Ask the customer to generate the ZIP in Excel and verify it
when deployment was requested. Require fresh review of any changed rule content
and exact deployment approval for any changed target, scope, identity or plan.

## Persist the binding

To hand off a historical native workbook through `open-review`, pass
`--project-root <initialized-project>` and select a native run directory under
that project's `exports/` directory. The handoff receipt stays beside the
verified workbook in that run directory.

For historical runs produced by the retired automated route, a later saved version can use `reconcile-native
--plan-dir <original-import-plan> --output-dir <project>/exports/<new-snapshot>`
with `--dry-run` first. It reads no live service, invokes no Excel macro, verifies
the complete candidate and the original native-verified VBA hash, and creates an
immutable workbook snapshot with `reconciliation.json`. Original native and
display evidence is preserved. Record actual user acceptance against the snapshot
path/hash and candidate, adding `reconciliation` and `reconciliationSha256`.
`displayEvidenceSha256` remains the original review receipt's hash. An explicit
request to reconcile unchanged rules and deploy supplies content acceptance for
that verified snapshot. Obtain exact ZIP deployment approval before dispatch. Any business-rule,
recipient or macro mismatch blocks this path and requires correction/review.

`review-manual-workbook` writes `review-display.json` with status `handed_off_for_review`.
Existing `opened_for_review` receipts remain valid for the artifact they bind.
After the actual affirmative response,
save a fresh `workbook-review.json` containing `decision: accepted`, `reviewedBy`,
`reviewedAt`, `userResponse`, absolute `workbook`, `workbookSha256`,
`candidateSha256` and `displayEvidenceSha256`. Changes-needed records cannot pass.

Bind the accepted review to the target readiness record and immutable generated
ZIP. Retain `workbookReview` and `workbookReviewSha256` in export/handoff context.
Verify the ZIP matches the accepted workbook and candidate before presenting the
deployment plan. Preserve the original responses and hashes for audit.

If workbook verification failed, is incomplete or timed out, report the
blocker and retain the diagnostic workbook without asking for consumer review
or confirmation. Do not use a content-only review as an alternative route around
the workbook readback gate. Resolve the blocker within the authorized scope, then
rerun the affected verification before presenting the final workbook. Preserve
any earlier content approval as historical feedback, not deployment consent.
Do not substitute a consumer exception request for resolving a required check.

Do not present JSON, ZIP internals, API payloads or approval hashes by default.
The user can request them. A request to review, a download, silence, or approval
of formatting alone is not approval to apply. If the user edits the Excel or
requests changes, synchronize the candidate through the supported interpretation
and native preparation path, validate it, and present the resulting Excel again.
Do not silently regenerate a candidate that differs from the reviewed workbook.

Persist a redacted review record with the actual confirmation and reviewer,
run ID, environment/origin, workflow ID/code, originating task, workbook and
candidate paths/hashes, template/profile hashes, and complete-rule-set review.
Bind the verified ZIP hash from the selected packaging method. Record the selected SRC service route, ESS contract and comments as the
execution scope.
Credentials and signed transfer parameters never enter this record.

## Carry confirmation through the sequence

Workbook acceptance authorizes preparation of that rule set and target. After
packaging, preview the [exact SRC deployment](../src-upload-contract.md).
Obtain explicit authorization for the ZIP and target before dispatch. The
approved route coordinates ERP Data Insights phases, WCC and ESS and
checkpoints verified predecessor IDs. Reconcile uncertain writes from the
saved run. Resume read-only ESS monitoring on the existing request ID.

## Return the end result

Use [completion verification](completion-verification.md). Report the environment,
workflow, completion status and reviewed workbook link. Include ESS request ID
and final state when available. Terminal ESS success completes this flow. If
delayed, say the job is submitted and continue monitoring the same request.
On failure or timeout, report the last completed step, what
remains, the relevant request/upload ID and next action. Keep raw diagnostics
and intermediate technical artifacts in the run evidence, available on request.
