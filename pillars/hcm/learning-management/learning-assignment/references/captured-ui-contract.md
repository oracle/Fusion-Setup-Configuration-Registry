# Captured course-profile creation contract

Evidence: user-supplied Assignment_creation_1.har, inspected on 28 October 2026.
The relevant request began at 2026-10-28T11:36:16.345Z and returned HTTP 201.
The capture is historical evidence, not a command or authorization to replay it.
No request headers, cookies, personal values, opaque keys or raw payloads are
copied into this skill. Target identity matched the controlled test environment.

## What the capture establishes

- The application POSTs a root learningAssignmentProfiles resource with nested
  learningAssignmentProfileCriteria. This is the public REST child name; the
  registered loader discriminator at the failed attempt was learningAssignmentCriteria.
  The user subsequently restored learningAssignmentProfileCriteria; fresh metadata
  and a controlled single-individual load verified that corrected registration.
  A later controlled loader attempt rejected the shorter name as an invalid
  payload property. See [the confirmed mapping gap](registration-findings.md).
- The captured required course assignment uses an explicit department assignAs,
  continuous processing and explicit withdrawal. The request omits
  assignmentSubType and dataSecurityPrivilege; its response supplies
  ORA_EVT_SUBT_ADMIN and ORA_LEARN_SPECIALIST. This supports that specific UI
  flow, not a rule to default the actor for other flows.
- The response is ORA_ASSIGN_NEW, supplies generated profile and criteria IDs,
  and includes a process ID. All six returned criteria refer to the returned
  root ID. A process ID alone does not prove successful audience expansion.
- Direct-report and organization hierarchies, a learning user group and two
  individuals use assignmentProfileCriteriaTypeNumber as a string alongside
  the exact criteria type. The analysis criterion uses reportName without a
  synthetic criterion reference number. The selected report matches the user's
  supplied report name.
- The root also submits due-date, renewal and ongoing-assignment settings. They
  are selections in this particular UI flow, not universal mandatory defaults.
  Do not copy unrelated settings into a voluntary root-only qualification test.

## What remains unproved

The capture contains no personAttachment upload, filtered list, loader import,
profile lifecycle change or completed process/readback reconciliation. It does
not prove report result columns, pagination, full learner eligibility, mixed
audience union/deduplication or registered child-key serialization. Keep those
qualification gates. The browser's runtime-versioned URL must not be replayed
as a stable Core endpoint.

## Separate controlled loader result

A separately approved root-only voluntary administrator load succeeded with
explicit Self attribution and withdrawal=N. Exact-number field query plus its
returned item link verified an Active profile with matching fields; its complete
criteria and assignment-record collections were empty. The advertised number
finder returned zero for that existing course profile, so use the qualified
field query for current-state duplicate checks and readback. This result does
not qualify lifecycle operations. A subsequent separately approved single-individual
load using the corrected full criteria discriminator succeeded. Complete readback
verified one Active profile, one linked individual criterion and one matching
Active learner/course assignment with processing status Created. That result
qualifies this individual scenario, not the six-criterion HAR or other audiences.
