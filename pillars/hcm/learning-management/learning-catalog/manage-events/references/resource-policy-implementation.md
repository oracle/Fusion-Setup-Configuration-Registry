# Instructor, supplier, capacity and waitlist increment

## Set-aware resource selection and session refresh

Before offering classroom, instructor or supplier selections, read the current
effective `ORA_WLF_LEARN_FILTER_BY_SET_MAPPING` through Core Profile Options.
When Y, also inspect the canonical HCM Set-filter profile and its deployed alias
when the canonical definition is absent, following the Learning Resources owner
contract. Record the effective filtering context with the target, principal,
lookup criteria and completeness. Do not invent a Set, default COMMON, or add
unsupported finder parameters. Keep the same identity, activity schedule and
resource criteria when comparing UI and REST results.

For a successful, complete lookup with zero matches, explain the current filter
value and use `event_guided_intake.next_questions` with `resource_lookup`:
`outcome=empty`, a business `label`, `required` from the actual delivery contract,
and current `effective_set_filter=Y|N`. These are dialogue inputs, not access
evidence. Retain the original selection while asking:

- Continue without this resource only when it is optional and the user explicitly
  removes it. Recapture and revalidate changed input; never silently drop fields.
- When filtering is enabled, keep it enabled and repair scoped access, or review
  changing the Site profile. Disclose the environment-wide effect on instructors,
  classrooms and suppliers and related Set ownership checks. Route changes through
  Core Profile Options with current privilege, level and before-value checks and
  exact target/payload approval. A recovery choice is not execution approval.
- When filtering is already N, offer a corrected reference or another resource;
  do not propose another disable operation as a fix.

A required classroom for in-person delivery, or an instructor required by a
provider contract, cannot be skipped. Offer correction or preserving the proposal
for later; a Draft proposal is allowed but execution still requires its create
contract. Zero results do not prove a missing role or deleted resource. Denials,
expired authentication, partial paging and transport errors are blockers rather
than empty results, and must not become a suggestion to weaken filtering.

After a successful filtering change, set
`resource_filter_session_refresh_required=true` in dialogue state and stop before
further selection or Data Loader preview. Ask the user to sign out and sign back
into Fusion, and renew Core authentication through the shared authentication
skill. Never handle passwords or infer completion from approval of the profile
change. Revalidate the target/principal and effective profile, then rerun the
same resource lookups with new session evidence. Only after that succeeds clear
the refresh flag and replace stale `resource_lookup` findings. Invalidate affected
resource evidence and previews; never reconstruct Core approval or replay a load.
If results remain empty, return to the choices above and preserve the proposal.
The dialogue helper neither logs out users nor performs profile changes itself.

`event_resources.resolve` accepts exact accessible names, numbers or IDs for
Learning instructors and training suppliers. It follows the working Learning
Resources owner contracts: supplier selectors reuse `supplier_search.query`;
instructor numbers use the exact-number finder and other selections use the
complete accessible directory. Every selection is reread by canonical number
and must retain its identity, label and applicable person linkage.

Current non-date-effective resources require Active status using the consuming
`ORA_WLF_RESOURCE_STATUS` LOV, including enabled/effective lookup evidence.
They do not send optional `SysEffectiveDate` object parameters or claim future
date-effective status coverage. Temporal resource attributes block pending
owner qualification. The requested interval is retained; instructor activity
availability is checked separately. The underlying instructor person must be
uniquely visible through the owner's `workersLov` finder with ACTIVE assignment.
Zero/multiple matches, changed identities, missing fields and denied reads block.

`prepare_supplier` resolves a business reference before capture and maps its
canonical number to registered `eventTrainingSupplierNumber`, rejecting an
existing conflicting selection. It preserves original input in resource_intent.
The create/activation resource preflight independently revalidates the supplier.
Activation snapshots, Draft-update preservation and create readback now retain
the supplier and additional waitlist policies.

`instructor_availability` implements read-only exact-window checks through the
advertised schedule finder and excludes a persisted activity's own booking when
its identities are supplied. Missing/inactive/ambiguous/conflicting or Undefined
results block. Only `ORA_BOOKING_AVAILABLE` satisfies availability.
It does not create a provider account or substitute a resource.

Availability requests use `event_resources.availability_parameters` for both
classrooms and instructors: date boundaries remain separate and clock strings
use the qualified AM/PM format (for example, `10:00 AM`). Do not send ISO clock
strings (`10:00:00`) to these finders. Source `LearningClassroomsVO.xml:837` and
`LearnCalendarUtil.java:535-562` explain why a failed preferred-time parse returns
null UTC bounds and therefore Undefined. previously observed target read-only comparison reproduced
Undefined with ISO clocks and Available with AM/PM clocks for the same slot.
Data Loader activity timestamps remain ISO values with offsets. Midnight/noon
and overnight end dates are preserved; nonzero seconds/fractions block lookup
qualification instead of silently rounding the requested interval.

The previous Undefined acceptance exception is removed. Old policy/confirmation
flags never waive an Undefined, missing, unavailable or unknown response. Refresh
resource evidence and previews after this correction; never reuse accepted
Undefined findings from earlier runs. Available is a conflict-check result, not
proof of a new reservation. Unknown target preference formats require owner
qualification; never reinterpret Undefined as Available to hide a parsing issue.

Instructor encoding is source-verified: Events handler
LEActivityInstructorsHandler.java in FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64,
revision /st_fusionapps_pt-v2mibhcmbronze/16 (2026-02-17), lines 74–86 splits
commas, trims and deduplicates; lines 318–352 resolve resource numbers to
instructor resource IDs and create activity bookings. Source URL:
unpublished implementation evidence

prepare_instructors resolves name/number/ID selections to comma-separated Learning
instructor numbers before capture. Duplicates and conflicting selections block.
The resource preflight checks every instructor's date eligibility and schedule.
Activation/update snapshots preserve instructor fields. Virtual provider
relationships and existing-event instructor maintenance remain separately scoped.

`event_capacity_waitlist.validate` runs in schedule-resource preflight for create
and activation and in Draft-update collection. It checks positive maximum,
minimum <= maximum, strict integer/flag values, waitlist limit enablement,
inactive limits, cutoff/seat acceptance applicability and current enabled,
effective configured joining-rule codes. Joining-rule Draft updates now pass
through the same current owner lookup. Omitted fields remain unchanged on update.

## Live verification after session renewal

Core successfully renewed the shared configured target session on 2026-10-30. Instructor
and supplier Describe reads passed, including advertised exact-number finders
with SysEffectiveDate and the instructor schedule-aware findByWord contract.
All three enabled/effective configured waitlist joining rules passed read-only
policy validation. Full Events regressions: 122 tests passed.

Historical diagnosis before the owner-aligned resolver correction:
Both requests below return HTTP 400. The supplier diagnostic is error 27519:
URL request parameter finder is not valid.

- learningInstructors: finder=findByInstructorNumber;instructorNumber=OLC172023,SysEffectiveDate=2026-11-15
- learningTrainingSuppliers: finder=findByTrainingSupplierNumber;trainingSupplierNumber=OLC213110,SysEffectiveDate=2026-11-15

These were read-only probes; no association or booking was created. The corrected
resolver no longer forces this optional object parameter on current resource
identities. A genuinely date-effective resource contract remains blocked until
qualified. Empty accessible resource collections remain a separate live blocker;
successful URL/Describe reads do not satisfy resource identity, schedule, terminal
Data Loader processing or persisted association readback. Learner waitlist
outcomes remain untested.
Evidence: state/runs/20261030-events-resource-live-reads.json.
