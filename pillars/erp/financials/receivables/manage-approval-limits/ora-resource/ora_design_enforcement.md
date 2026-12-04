# Approval Limit Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and authority | Resolve recipient and operator independently; reject self-maintenance |
| 2 | Supported design | Enforce current UI scope, explicit bounds and exact identity uniqueness |
| 3 | Duplicate result | Require completed selected-source absence before CREATE |
| 4 | Package integrity | Validate only requested new rows against current target template |
| 5 | Preview handoff | Disclose resulting approval authority and related operational ceilings |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Recipient equals authenticated operator | Error | resolve_approval_limit_user | Same resolved user identity; configured usernames alone are insufficient | Use a separately authorized operator for the requested recipient; never bypass Oracle validation | No automatic identity switch |
| Explicit amount range | Error | | AmountFrom greater than AmountTo | Ask for corrected bounds; equality, zero, entirely negative, entirely positive and cross-zero ranges satisfy ordering | No automatic swap, absolute value or widening |
| Existing or duplicate candidate triple | Error | select_approval_limit_duplicate_source | Same canonical username, document type and currency in target or candidate, regardless of reason, primary flag or amounts | Stop CREATE and disclose conflict; update requires separately supported intent | No silent upsert or duplicate removal |
| Duplicate evidence missing or failed | Error | select_approval_limit_duplicate_source | No qualified complete REST result and no qualified completed FSM fallback | Obtain required current evidence; never treat HTTP failure or an empty template as absence | Only declared fallback |
| Legacy CM or reason-specific/primary-approver request | Error | | Requested design exceeds three current UI document types or forced NA/N contract | Route unsupported credit-memo approval design separately | No conversion to CMREF |
| Candidate and template | Error | verify_approval_limit_package | Unrelated exported rows, copied IDs/audit values, wrong task, unknown columns or inconsistent ASM metadata | Rebuild only requested new rows through calling Run Book | Requires validation of new artifact |
| DFF requested | Error | | Deployed context/segment contract or required values missing | Obtain exact target DFF metadata through the owning workflow before preview | No guessed context or copied source values |
| Receipt write-off | Warning | | None for setup-only creation; operational-readiness assertion requires separately verified applicable system-option limits | Explain that system write-off ceilings still apply; do not claim the saved user range overrides them | No related setup changes |

The triple identity is established by the current EO UniqueAltKey and FSM VO
AltKey, rather than the older public table's four-column physical index. A
different reason or disjoint amount range must never bypass duplicate detection.
No document-type-specific nonnegative rule is inferred: both signed bounds are
explicit business choices, and the entity's comparison permits equality.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_approval_limit_user | Every recipient | Canonical identity, active status, comparison with authenticated operator | ora_reference_lookups.md |
| select_approval_limit_duplicate_source | CREATE | Selected source and qualified count/absence | ora_reference_lookups.md |
| verify_approval_limit_package | Final candidate | Format receipt and candidate binding | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APL.ENFORCE_DESIGN | decision | 80 | design_enforcement | pass->APL.EXECUTION_GATE;blocked->APL.HANDLE_ERROR | APL.CHECK_DEPENDENCIES | stop | Evaluate every applicable design gate; warnings remain visible in preview |
