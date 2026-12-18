# Processing Frequency

For supported administrator Continuous creates, frequency controls the requested
audience reevaluation cadence. Use the current target's offered choices. The
setting does not establish an exact next-run time, time zone, scheduler health,
the actual interval behind Default or successful future reevaluation.

## Prepare before building native audiences

After normal route/readiness, target/principal, scope and read-access checks,
select `resolve_assignment_configuration_choices` for `processingFrequency`.
The existing `profile_choices.read_choices` uses current Profiles Describe,
`processingFrequencyLOVVA`, and the advertised same-origin commonLookupsLOV
finder for `ORA_WLF_LRN_ASSGN_PROCESS_FREQ` through Core REST GET. Fully page
enabled/effective choices; denied, missing, changed or incomplete evidence blocks.
Do not invent codes from labels or unit-test placeholders.

Use `profile_processing.prepare_frequency` with the effective profile/origins,
current loader schema, Profiles Describe, choice observation, bound context,
product date and aware time. `meaning` accepts one exact current displayed choice;
native input uses `processingFrequency`. Both supplied together must agree.
Ambiguous meanings, explicit blanks and unsupported codes require correction.

Ordinary default precedence still applies: user, independently resolved values,
applicable item, tenant, delivered. If no effective value was supplied for
Continuous, use source-backed `ORA_WLF_ASSGN_PRO_FREQ_DEFAULT` only when current
writable metadata and the current choice list accept it. Mark its origin
`Inherited/defaulted: delivered`. This does not claim that contextual Redwood
metadata rules were evaluated. A removed Default choice needs an explicit valid
choice; never substitute another cadence. Current evidence is valid for at most
five minutes and must match the product date and configured origin. The host's
Core session establishes the principal; dictionaries and digests are not access
attestations.

Prepare the effective profile before constructing `CapturedMixedAudience` or a
native source: its root must include the resolved frequency. Pass original user
inputs, the same current metadata and choice observations to
`profile_preparation.review_for_proposal(configuration_choices=..., profile_describe=...)`;
pass a selected business label as `processing_frequency_meaning`. The reviewer
returns `frequency_preparation`, effective native fields and origins. Standalone
frequency preparation does not replace create-scope, catalog or audience checks.

Once has no frequency. `profile_defaults.resolve_defaults` removes inherited
frequency on a mode switch, while explicit frequency or a supplied meaning
remains a conflict for correction. Retain original user inputs and rebuild the
proposal after mode/frequency changes. Events retain their Once-only contract.
Required and Voluntary Continuous creates can both use frequency. Evaluate As uses its [secured selection contract](profile-evaluate-as.md) and
requires its own fresh observation/preparation.

## Proposal, capture and readback

Show the selected displayed frequency, native value and origin in the proposal.
Use the existing proposal version/digest and Core immutable preview/approval.
Collect acceptance of proposed defaults in the named profile's intake under
[per-profile input scope](friendly-intake.md#per-profile-answers-and-explicitly-shared-values).
Reusing a frequency across profiles requires explicit shared-value confirmation.
This input choice is separate from Core's single execution approval.

Bind each selected preparation to the existing native population with
`bind_frequency_population`, using its exact `AssignmentProfileImportKey`.
At `awaiting_task_rules`, compare the complete selected batch against the actual
Core session `records` with `validate_frequency_capture`. It checks frequency,
processing mode, exact root keys, stale evidence and capture scope. Source edits,
extra/missing roots and changed settings block before preview. A digest is only
an integrity guard. It never authenticates source capture or authorizes loading.

When renewal/validity is also selected, keep both preparations. Bind and check
both against the same final population/Core records using their respective
helpers. One does not replace the other.

After terminal successful loading, the declared Core profile readback must
include `processingFrequency`, `processingRule`, `assignmentProfileId`,
`assignmentProfileNumber`, `learningItemId` and `assignmentType`. Use the
same-origin item link returned by exact-number resolution, verify current
readable attributes and retain the original successful load receipt separately.
`reconcile_frequency` compares the retained captured expectation, not a newly
read input workbook. A changed/missing setting,
wrong profile/item/type, incomplete read or failed load is UNVERIFIED/nonzero.
For a generated number, pass `resolved_profile_number` from the
[independent profile resolution](profile-contract.md#generated-numbers-after-a-successful-create).
A profile ID in the import receipt is optional; any supplied ID must agree.
Long-running jobs do not expire the original readback expectation or confer new approval.

`VERIFIED_FREQUENCY` proves saved frequency/mode only. Continue separate existing
audience, assignment, processing and ingestion checks; no future-cycle or
schedule-time claim follows from it. Never replay a load to repair readback.

## Source and verification

Read-only Claw VBS inspection on 12 November 2026, Main-HCM-Learning,
learning-administration-ui, main; displayed index 2026-11-12 14:07:53 UTC:

- Payload cleanup (maintainer source evidence retained outside distribution), revision `50eaa763e7883e0e3f452c2edcf3f84182eb0d89`, lines 161–215: Once/unsupported items remove frequency; Voluntary Continuous retains it.
- Continuous layout (maintainer source evidence retained outside distribution), lines 124–133: required Continuous frequency, honoring resolved visibility, separate from Run As.
- Delivered metadata (maintainer source evidence retained outside distribution), same revision, lines 380–396: Default code and caption.

Index evidence is not deployed-release parity. Current target metadata/choices
remain mandatory at execution. Tests cover synthetic current choice reads,
mapping/default precedence, Required/Voluntary catalog combinations, Once
cleanup, stale/invalid evidence, native Core serialization/capture, and saved
mismatches. Live frequency-specific creation/persistence and actual future
cadence remain unverified by this implementation.
