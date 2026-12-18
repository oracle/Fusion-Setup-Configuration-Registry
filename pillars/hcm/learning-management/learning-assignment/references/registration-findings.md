# Criteria registration and create-identity findings

## Current checkpoint

After the user restored the full business-object identifier, a fresh Core schema
and template read on 28 October 2026 confirmed
`learningAssignmentProfiles -> learningAssignmentProfileCriteria -> personAttachment`.
The old discriminator is absent from the returned component map. The corrected load succeeded with one object loaded and no failures. Complete
independent readback verified one Active voluntary administrator profile, all
supplied business fields, one individual criterion linked to that profile and
one matching learner/course assignment with Active status and Created processing
status. The generated record identity is present. This qualifies the tested
single-individual course scenario and resolves LAP-CHILD-NAME for the corrected
registration; attachment uploads, other audience methods and lifecycle operations
remain separately unqualified. FSCR supports the 33-character
discriminator by using a shortened worksheet label and restoring its full name
in the DAT section. Do not shorten the registered identifier to satisfy a
worksheet-label recommendation.

## Previous failed attempt

The 28 October 2026 controlled single-individual load failed with zero objects
loaded. The detailed server error was:

> Invalid attribute "learningAssignmentCriteria" in the payload.

Independent exact-number readback returned no profile. This failure does not
invalidate the earlier successful administrator root-only qualification.

## Confirmed mismatch

| Evidence | Value |
| --- | --- |
| Registered criteria discriminator at the failed attempt | learningAssignmentCriteria |
| APEX Business Object Name / Identifier at the failed attempt | learningAssignmentCriteria |
| APEX Resource Name | learningAssignmentProfileCriteria |
| Current Fusion Describe child and successful UI HAR nested property | learningAssignmentProfileCriteria |
| Property rejected by the approved loader attempt | learningAssignmentCriteria |

The APEX Resource Name is already correct. Do not claim that simply changing
that field fixes the problem. The evidence establishes that the effective
registered loader path emitted the discriminator as an invalid nested property;
it does not yet isolate whether publishing or server serialization ignored the
resource mapping.

The local Core archive builder converts the workbook into a DAT member using
the live registered section discriminators; it does not construct the nested
REST JSON at that step (`core/data-loader/scripts/upload_and_initiate.py`,
`prepare_archive`, lines 550–580 in the inspected checkout). This supports
investigating the effective registration and downstream loader rather than
renaming a local worksheet. It does not establish which downstream component
introduced the invalid property.

Read-only ADE Code Search covered all 42 `getBusObjFileDiscriminator` matches
under `fusionapps/hcm/components` in
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`, indexed 26 October 2026. The result
snippets did not isolate REST serialization. Narrower resource-name inspection
was interrupted by browser timeouts; no server mapping implementation or
deployed-source equivalence was established. The correction alternatives below
therefore remain conditional.

## Correction history and remaining acceptance

The required correction was to make the criteria component serialize under
`learningAssignmentProfileCriteria`. Review the published mapping against the
APEX Resource Name. If the supported loader requires discriminator/resource-name
equality, align the identifier through the registration workflow, regenerate
the template and preserve the `personAttachment` parent relationship. If aliases
are supported, correct the published mapping or serializer instead. Do not
rename only the local worksheet or bypass Core with a direct REST POST.

After correction, refresh Core metadata and template. Confirm the criteria
discriminator, REST property, keys and attachment ancestry; create a fresh
source from that contract; repeat exact duplicate and scoped person checks;
and obtain a fresh Core preview approval. Do not replay the failed approval.
Acceptance requires terminal load success, one correct criteria row linked to
the new profile, and independent learner-result reconciliation.

If the old effective mapping is encountered again, any criteria-bearing load
has blocker `LAP-CHILD-NAME`. The full-name registration has now passed the scoped single-individual load
and independent readback. Attachment presence and this individual result do not
qualify file upload, binary linkage or list expansion.
The previous scoped waiver allowed a qualification attempt; it is not permission
to repeat a known failing mapping unchanged. No registration edit or publication
was performed by this skill investigation.

## Direct-report criterion identity — 30 October 2026

A later direct-report create failed with Fusion error 27127, reporting effective-date
gaps or overlaps for AssignmentDestinationDEO. Its error key matched the supplied
criterion source ID; a complete exact-number read found no saved profile. A fresh,
separately approved source omitted the optional generated assignmentProfileCriteriaId
and succeeded with five Active/Created voluntary learner assignments. Keep the
manager reference ID/number and parent import key; the generated criterion ID is a
different identity. This is not a blanket instruction to remove person-file
criterion/attachment linkage or reinterpret every date error. See the
[direct-report contract](direct-reports-contract.md) for scoped preparation, recovery
and acceptance limits.
