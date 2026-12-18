# Direct-report catalog assignments

For audience verification, apply [released creation and requirements compliance](released-create-compatibility.md).
Ordinary single or mixed manager-hierarchy creates retain Fusion expansion and complete
post-load reconciliation; advance eligible counts are unverified and requirements audience
compliance is partial. Strict or explicitly requested pre-submit verification
still requires its qualified reader. All other checks and target holds remain.

## Supported create scope

An administrator may create a required or voluntary assignment for a course,
learning path or self-paced item, processed Once or Continuous,
with exactly one **Direct reports** criterion (`ORA_DEST_DIRECT`). Resolve the
manager through the existing scoped Learning Audience person reader; preserve
the user's exact selected person. Ask whether an ambiguous audience label means
a manager hierarchy or a saved Learning group instead of treating them as equal.
Keep an effective user/default Assign As value and its origin, verified against the current advertised LOV.
The acceptance run selected Self; do not infer that as a reusable default. Resolve the effective current attribution and the selected administrator actor.

This scope passes `validate_execution_scope` without a readiness override.
The full organization hierarchy (`ORA_DEST_ORG`) has its own
[organization create contract](organization-hierarchy-contract.md); select it
explicitly rather than substituting direct reports. Follow the
[administrator create matrix](administrator-create-contract.md) for due rules,
withdrawal policy and catalog identity. For multiple/mixed criteria use the
[mixed-audience contract](mixed-audience-contract.md), keeping one profile and
complete combined readback. Manager/self initiating actors, groups and lifecycle
operations retain their blockers.
Each new load still needs current identity, privileges, metadata, source checks,
the actual unwaived Core task plan and one contextual Core preview approval.

## Native source preparation

Use `scripts/direct_reports.py:build_create_population` with the selected profile,
the independently resolved manager's PersonId/PersonNumber and current Core schema.
It returns two in-memory source sections:

- `learningAssignmentProfiles`: the selected create fields and native
  `AssignmentProfileImportKey`.
- `learningAssignmentProfileCriteria`: `RestAction=POST`, the matching parent
  import key, `assignmentProfileCriteriaType=ORA_DEST_DIRECT`, and the manager's
  exact `assignmentProfileCriteriaTypeId` and `assignmentProfileCriteriaTypeNumber`.

**Omit `assignmentProfileCriteriaId` on this create.** Fusion generates the new
criterion ID. There is no personAttachment descendant requiring a local criterion
key. A LOCAL key classification or a generated sample value does not authorize
inventing or reusing a server criterion ID. Preserve the distinct person-file
workflow's qualified native criterion/attachment linkage; this omission rule
does not change attachment sources, updates or existing-record identities.

The helper verifies exact root/criterion ancestry, supported source fields and
the native parent import-key mapping. It does not serialize DAT/ZIP, capture a
source, read Fusion, attest privileges or authorize execution. Pass its returned
population through Core's ordinary source preparation and persistent capture.
Evaluate the policy on Core-captured rows before asking for approval. A supplied
generated criterion ID returns `GENERATED_CRITERION_ID_ON_CREATE`; correct the
source and start a new capture instead of waiving this finding.

## Failed trial and corrected acceptance — 30 October 2026

The initial approved trial loaded zero objects and failed one. Fusion returned
HTTP 400, error `27127`, reporting effective-date gaps or overlaps for
`AssignmentDestinationDEO`; its error key matched the explicitly supplied
criterion source ID. A complete exact-number read found no saved profile.
That diagnostic alone does not prove an invalid assignment start date or a
general effective-dating defect.

The corrected source omitted the optional generated criterion ID, preserving
the business choices, resolved manager and parent import-key linkage. Fresh
Core validation and a separately approved load succeeded: one loaded, zero
failed, and no data-set, failed-line or object errors. Independent readback via
the returned profile item and complete child collections verified matching
profile fields, Active status, one exact direct-report criterion, a server
audience count of five and five unique Active/Created voluntary assignments
linked to the same profile and course. No separate process action was invoked.
The difference supports this source preparation correction; it does not establish
that every `27127` error has the same cause. Target receipts and business/person
identifiers remain in the project only; reusable examples/tests use synthetic data.

For a similar failure, retrieve the full Core status/error diagnostics, reconcile
the original receipt and exact profile number, then inspect the selected source
identity mapping. Do not automatically change dates, replay the failed load,
remove learners or invoke process to repair a failed create. Any corrected retry
requires a fresh captured source and a new Core preview approval.

## Business readback and evidence limits

After terminal successful load, follow the returned same-origin profile item and
criteria/assignment-record links. Complete pagination for both children; request
`reasonCodeMeaning` and all identity/status fields used by
`scripts/direct_reports.py:reconcile`. Supply the captured profile fields, the
current resolved manager, independent catalog item identity and actual Core readback.

Require an Active profile with every supplied business field matching, exactly
one generated `ORA_DEST_DIRECT` criterion linked to that profile and manager,
and a valid nonnegative `assignmentProfileCriteriaCount`. Reconcile the complete
returned assignments to that server count, checking unique learner/record IDs,
profile/item/requested-type identity and each assignment/processing status. Report
Active/Created successes, processing errors (including duplicate assignment),
pending, missing-count, duplicate and invalid results separately. A terminal
partial/error outcome stays nonzero; zero audience/records is **NO_WORK**, not
evidence that learners received assignments. No outcome authorizes replay.

The helper's verification basis is **the exact manager criterion, server audience
count and complete returned assignments**. No independent pre-load hierarchy
roster was captured in the acceptance run. Do not claim independently verified
workforce hierarchy membership, hardcode five expected learners, or reconstruct
a captured person-file baseline from the returned records. The pure helper
checks supplied observations; caller flags do not prove a real complete read.

The profile returned no processing job ID. Record the direct-report helper's
business result and its evidence basis directly; do not pass it off as the
captured-roster result expected by `bind_readback_completion`. Do not invent a
processing receipt or call process again. ESS job success, incremental ingestion
and search visibility remain unverified until their existing correlation,
metadata, privilege, duplicate and approval checks pass. This release introduces
no new process/ingestion job or general readiness waiver.

## Oracle contract

The current [criteria create schema](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-child-learningassignmentprofilecriteria-post.html),
reviewed 30 October 2026, marks `assignmentProfileCriteriaId` optional and exposes
the separate criteria type, person reference ID and reference number. Public
schema optionality alone does not attest registered loader behavior; the
corrected approved load and complete readback establish the scoped acceptance.

Broader required/Continuous/path/self-paced support is source-backed and regression-tested.
The live acceptance above remains the voluntary Once course case. Continuous
readback attests the observed initial snapshot, with future_processing_verified=false.
Verify required calculated due dates and preserve existing job/ingestion limits.
