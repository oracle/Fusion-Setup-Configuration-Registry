# Event assignment profiles

Administrator Required and Voluntary profiles can assign an existing scheduled
Event using the released Person, FILE, Directs, Org and existing User Group audiences, individually
or mixed. Reuse the [administrator create workflow](administrator-create-contract.md),
Core Data Loader validation, immutable preview approval and processing/readback.
This extension has source and synthetic regression evidence; live Event
assignment acceptance has not been run. No catalog or Core source changes are
required, and this contract does not authorize an external operation by itself.

## Resolve the Event independently

Select `family='event'` explicitly. Use the catalog owner's read-only
[resolve_event_identity](../../learning-catalog/manage-events/ora-resource/ora_reference_lookups.md)
through the declared Core client: `learningEvents` with its advertised exact
number finder or `PrimaryKey` ID finder, then the returned same-origin item link.
Retain exact ID/number, delivery subtype, lifecycle, publication/effective dates,
schedule/time zone, capacity/waitlist controls and current specialist access.
Require current eligible owner state. Draft, cancelled, closed, inaccessible,
ineffective or otherwise ineligible Events cannot be repaired by this workflow.
For a supplied title without a number/ID, use the assignment-owned
[Event title discovery](event-title-lookup.md) before the exact owner identity
read. One exact match resolves automatically; multiple matches require selection
by Event number and schedule. A catalog search result alone is insufficient.

The Events owner exposes `ORA_IN_PERSON` or `ORA_WEBINAR` delivery subtypes.
The assignment model uses `ORA_ELEARNING`, with `ORA_EVENT` category distinguishing
Events from self-paced learning. A generic `ORA_ELEARNING` owner observation must
also expose `learningItemCategory='ORA_EVENT'`; category alone or a search-index
discriminator is insufficient. A self-paced `ORA_LEARNING_EVENT` format remains
self-paced learning. Never send `ORA_EVENT`, `ORA_IN_PERSON` or `ORA_WEBINAR` as
the profile type. Prefer item ID/number with derived/read-only type omitted.

## Event restrictions

- Processing is **Once** (`ORA_WLF_ASSGN_PRULE_ONE_TIME`). Preserve and block an
  explicit Continuous request with `EVENT_ONCE_REQUIRED`; do not silently change it.
- Required assignments need **On a specific date** (`ORA_SPECIFIC_DATE` plus
  `assignmentDueDate`). Relative quantity/unit fields are unsupported. A missing
  or incompatible deadline returns `EVENT_SPECIFIC_DUE_REQUIRED`; do not copy the
  Event end date or a relative learning default to manufacture a deadline.
- Voluntary assignments have no due rule, under the existing profile validator.
- Event renewals remain unqualified (`EVENT_RENEWAL_QUALIFICATION_REQUIRED`).
  Keep advanced validity/prior-completion requests subject to their existing
  current configuration qualification; Event selection does not qualify them.
- `increaseMaximumCapacity=Y` remains blocked with
  `EVENT_CAPACITY_QUALIFICATION_REQUIRED`. Preserve current capacity/waitlist
  behavior; never enlarge capacity or waive prerequisites to force assignment
  success. Prerequisite and initial-status overrides retain their existing gates.

Offer Event in conversation and workbook intake, restrict its processing/deadline
choices as above, and preserve incompatible supplied input for correction. Run
`validate_catalog_item` on both proposed and actual Core-captured profiles; its
Event guards apply even when `learningItemType` is omitted. Run the existing
profile, audience, readiness and task rules as well. The general three-family
Once/Continuous cross-product does not apply to Events.

## Complete readback

Carry `family='event'` (or `item_family='event'` for hierarchy readback) rather
than inferring it from `ORA_ELEARNING`. Verify the saved profile's generic type,
independent Event ID/number, all supplied fields, exact criteria/file linkage
and complete learner outcomes. For FILE use its existing complete-set reconciler
after separate profile/criterion/attachment verification. Required Active/Created
records must expose the requested specific due date. Pending, waitlisted, error,
duplicate or mismatched outcomes must remain visible and cannot be counted as
Active/Created acceptance merely because the load or job succeeded. Do not
replay a create, raise capacity or change enrollment status as a repair.

## Source and release limits

Read-only Claw-guided browser Code Search on 5 November 2026 inspected
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`, under
`fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/`:

- `events/assignments/profiles/persistence/DefaultAssignmentProfilePersistenceHelper.java`,
  lines 199–237: creation invokes Event-specific validation; generic eLearning
  plus Event category requires an explicit Required due date, rejects relative
  due quantity/units, and rejects internal dynamic processing `Y`. The external
  Once/Continuous mapping remains the existing profile source contract.
- `events/assignments/profiles/pojo/AbstractAssignmentProfileDetails.java`,
  lines 594–624: generic eLearning is an accepted assignment model family.
  Its displayed index timestamp was 5 November 2026 04:22:47 UTC. No dated
  ADE label/file revision or deployment equivalence was established.

Latest available public guidance checked on 5 November 2026: Oracle's
[26D Learning readiness](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/26D-learning-wn-f52320.htm)
and current versionless [assignment guidance](https://docs.oracle.com/en/cloud/saas/talent-management/famla/create-and-manage-learning-assignments.html),
[Events identity API](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningevents-get.html)
and [Profiles create schema](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-post.html).
The public Profiles type description is not exhaustive and its older actor
aliases are not payload templates. Event-specific processing/deadline restrictions
above come from source, not a claimed live acceptance test or a public promise
that every generic profile option applies to Events. Current target metadata,
access and owner eligibility must still pass on each execution.
