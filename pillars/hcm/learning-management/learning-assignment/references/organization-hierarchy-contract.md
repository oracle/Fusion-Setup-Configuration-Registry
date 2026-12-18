# Full organization-hierarchy catalog assignments

For audience verification, apply [released creation and requirements compliance](released-create-compatibility.md).
Ordinary single or mixed manager-hierarchy creates retain Fusion expansion and complete
post-load reconciliation; advance eligible counts are unverified and requirements audience
compliance is partial. Strict or explicitly requested pre-submit verification
still requires its qualified reader. All other checks and target holds remain.

## Supported create scope

An administrator may create a required or voluntary assignment for a course,
learning path or self-paced item, processed Once or Continuous,
with exactly one full reporting-hierarchy criterion (`ORA_DEST_ORG`). Preserve
this destination rather than substituting `ORA_DEST_DIRECT` or a saved Learning
group. Clarify an ambiguous organization label before choosing its meaning.
Resolve the selected root through the existing scoped Learning Audience person
reader and require an explicit actor, processing rule and current Assign As choice.

This scope passes `validate_execution_scope` without an override. Follow the
[administrator create matrix](administrator-create-contract.md) for due rules,
withdrawal policy and catalog identity. Multiple/mixed criteria use the
[mixed-audience contract](mixed-audience-contract.md). Manager/self initiating
actors and lifecycle mutations retain their existing blockers. Existing groups
have their separate [user-group contract](user-group-contract.md).
Current identity, privileges, metadata, duplicate checks, Core capture and the
ordinary immutable preview approval remain mandatory for every new load.

## Preparation and readback

Reuse `scripts/direct_reports.py` for both supported hierarchy types. Pass
`criteria_type="ORA_DEST_ORG"` explicitly to **both** `build_create_population`
and `reconcile`. The existing default remains `ORA_DEST_DIRECT` for compatibility;
never omit the argument for an organization request. Keep diagnostics from the
existing helper interface and identify the selected type in its result.

Use the same native root/import-key linkage and current scoped root ID/number
as the [direct-report source contract](direct-reports-contract.md#native-source-preparation).
Omit the generated `assignmentProfileCriteriaId` for this create without
attachment descendants. Do not invent a server ID or modify person-file linkage.
Run the policy on Core-captured rows and require a ready, unwaived task plan.

After successful load, follow the returned same-origin profile and child links.
Require an Active profile matching every supplied business field, exactly one
generated `ORA_DEST_ORG` criterion linked to that profile and the independently
resolved root, and a valid server audience count. Fully page assignment records,
including `reasonCodeMeaning`; reconcile the count, unique learner/record IDs,
item/profile/requested-type identity and every assignment/processing status. The root's
inclusion or exclusion is not inferred from the Direct reports destination.
Pending, missing, duplicate, invalid and processing-error results stay distinct;
partial errors remain nonzero and never trigger automatic replay.

## Live acceptance and limits — 30 October 2026

A separately approved administrator voluntary Once course trial selected Self
attribution, a current-day start and no due date. The native source omitted the
generated criterion ID. One object loaded with zero loader errors. Complete
readback verified an Active matching profile, one exact organization-hierarchy
criterion and 27 unique Active/Created assignments matching server audience count,
with no assignment errors. Receipts and business/person identifiers remain in
the project; reusable content contains no target-specific values.

The count is an observation, never an expected constant. No independent pre-load
workforce roster was captured. Verification rests on the exact root criterion,
server audience count and complete returned assignments. The profile exposed a
last-processed timestamp but no process ID. This verifies the observed business
outcome, not an ESS receipt, ingestion eligibility or search visibility. Follow
[processing and ingestion](processing-and-ingestion.md) without inventing a job,
reprocessing the profile, or deriving an independent roster from returned rows.

Broader required/Continuous/path/self-paced support is source-backed and regression-tested.
The live acceptance above remains the voluntary Once course case. Continuous
readback attests the observed initial snapshot, with future_processing_verified=false.
Verify required calculated due dates and preserve existing job/ingestion limits.
