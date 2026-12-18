# Learning-item profile resource contract

The title federation supports local preparation for Course, Event, Learning Path
and Self-Paced resources. Identity, profile persistence and recommendation delivery
are separate stages. Discovery and proposal preparation remain `liveReady=false`;
Core preview, privilege, approval and execution gates still apply.

The selected discovery workflow uses the existing Core authentication behavior.
Complete initial authentication before owner identity capture. During subsequent
Core reads, sign-in or authentication renewal may be requested under that workflow;
the same overall process deadline still applies. A failed or late authentication/read
leaves discovery incomplete. Recheck the selected identity and target before handoff.
This route does not require an existing-session-only Core option.

## Source-qualified scope

| Catalog owner resource | Underlying identity |
|---|---|
| `learningCourses` | Course |
| `learningEvents` | eLearning entity, `ORA_EVENT` category |
| `learningPaths` | `ORA_SPECIALIZATION` |
| `learningSelfPacedItems` | eLearning entity, `ORA_SELF_PACED` category |

For Self-Paced, public `learningItemType` is the subtype, not the underlying
entity discriminator. If returned, `DiscrLearningItemType` must be `ORA_ELEARNING`
and category must be `ORA_SELF_PACED`. Path's returned `learningItemType` must be
`ORA_SPECIALIZATION`. Event retains the shared Catalog identity checks. Dedicated
owner resources establish scope when optional discriminator fields are absent.
This contract does not admit Class offerings or Community resources.

The verified backend profile-resource save path does not enforce a generic Active
status or publication-date gate: its inactive/end-date rejection is commented out.
It validates resource shape/lookups and rejects deprecated Class offerings. The
four scoped owner roots do not supply Class offerings. Do not reinterpret an
Event as Class or copy individual recommendation-row creation constraints into
profile-resource preparation. The payload contains category and ID; the server
derives item type. The relation's `ORA_ACTIVE` status is not an item-status check.

The native Grow selector additionally applies persona security, status and date
filters. Scoped Catalog owner reads do not claim parity with that selector. Do
not filter discovery candidates by status to manufacture title uniqueness.

## Complete, session-bound handoff

`resolve_selected` seals the exact rechecked identity, original request binding,
provider policy and contract version. Expiry is five minutes from the oldest
required coverage/review/exact-read observation. The process-local key is never
persisted; evidence cannot be resumed after a process restart.

`prepare_and_capture_resources` prepares owner prerequisites and delegates to
`capture_resources`, which returns `resources` and `resourceScope` only when every input
is resolved and no question or blocker remains (`status=resolved_locally`). For
explicit choices, retain the original review and its fingerprint, resolve each
choice, then call `mapping_resources` with all original indexed identities.
No partial profile is released. Existing explicit Course and number/ID routes
remain unchanged.

The mapper accepts each `{'input': original_selection, 'discovery': sealed_proof}`
with `resourceScope`. It verifies the original unit fingerprint, resource index,
environment, host, principal, Run Book reference, policy and expiry. It retains
`resourceOrigins`; proposal construction repeats these checks and verifies each
criterion at its mapped position against the proposal target. Changed scope,
input, identity, expired coverage or restart requires rediscovery. These seals
protect ordinary callers from accidental substitution; they are not an access
credential or a boundary against arbitrary code inside the same process.

## Processing remains independently qualified

`eligibilityStatus=unverified` describes processing/delivery, not a permanent
profile-preparation blocker. Processing still excludes inactive/unavailable
resources, applies publication start/end day boundaries and item end-time checks,
and does not offer missing descriptors. Course/Specialization consumers normalize
their active statuses; eLearning uses `ORA_ACTIVE`.

Recipient access and engagement exclusions always apply to EMPLOYEE/MANAGER
attribution. Other attribution uses the independent ignore profile options
(default false; enabled by `Y`). Neither option bypasses resource status/dates.
Profile save alone does not prove processing success or delivery to any recipient.

## Verification provenance

Source inspection used the read-only `jkaribee_v2` ADE view at label
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64_261118.1700.S`. Durable evidence is under
`project/recommendations-main-flows-20261112/artifacts/shared/quality/issue-resolution/`:
`ssh-verification-20261119/verification-report.md`,
`bug-40321129-eligibility-source-20261119T060740Z/eligibility-rule-matrix.md`, and
`resource-contract-implementation-20261119T062045Z/` (supplemental Event/Path mappings).
This is source-backed local qualification, not deployed-version equivalence or a
live Fusion acceptance test. Requalify source-dependent behavior if the target
contract differs.


Self-Paced discovery uses current Catalog specialist search with required owner
access; fixture controls are optional diagnostics. Public title q is not a
qualified discovery/absence route. See
[name resolution](name-resolution.md#self-paced-search-qualification); review
freshness follows current access and identity reads, and public exact reads corroborate subtype.
