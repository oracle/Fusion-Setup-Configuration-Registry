# Guarded inactivation of Learning Resources

Applies to Training Suppliers, Classrooms and Instructors, including guided,
single-record Excel and bulk updates. Status replacement accepts `ORA_INACTIVE`;
this is intake intent, not proof that execution is allowed. An already inactive
record with no other changes is a no-op. Existing reactivation checks remain.

Use the shared [inactivation selection dialogue](interactive-intake.md#inactivation-selection-for-all-learning-resources)
for all three resource types: List, Search, 10 choices per page, Next/Previous
and Cancel. Retain exact supplied resource numbers. Listing/selection is not
execution approval and does not waive the gate below.

## Execution gate

`scripts/resource_inactivation.py` assesses the exact selected resource before
preparation. It requires live item PATCH, writable status metadata, Inactive in
the verified status LOV, and registered root loader columns for status, stable
ID/number routing and RestAction. Instructor/classroom status lookup uses the
existing declared ORA_WLF_LI_STATUS contract. Supplier lookup follows the status
attribute's `lovResourcePath`, its decoded finder/filter, and the matching
describe `rel=lov` link. When the normal describe exposes only `childRef`, fetch
the supplier describe with framework version 4, which exposes the registered
root LOV. Verify that the status attribute's name/type/mutability agree between
projections. Read the lookup type from metadata; never hardcode it as a fallback.
The observed supplier mapping is `commonLookupsLOV` with
`LookupTypeFinder;LookupType=ORA_WLF_RESOURCE_STATUS`.

This is the declared supplier LOV, not a replacement for a failed nested route.
Do not construct `/lov/LearnResourcesStatusLOV` from a childRef. Require complete
live lookup reads and both `ORA_ACTIVE` and `ORA_INACTIVE`. Bind the projected
describe fingerprint, resolved path/filter and returned codes into the preview.
Missing/conflicting mappings, unsafe links, denied/partial reads and HTTP 500
from the declared endpoint remain distinct blockers. Error diagnostics retain
only safe correlation IDs and machine error codes, never raw error bodies.

## All-resource policy: Fusion validation with an impact warning

Training Suppliers, Classrooms and Instructors may prepare with `eligible_with_warning` when the live
capability/loader gates above pass but dependency impact cannot be established.
Missing providers, incomplete coverage and unqualified existing usage produce
`dependency.outcome=unverified`, `validationMode=fusion`, a bound observation and
an explicit warning. This is the shared resource policy, not a workbook/environment
override or a fabricated qualified provider. Authentication, resource/person access,
Set, metadata, LOV and loader failures remain blockers. A complete, bound
provider assessment that positively identifies unsupported usage still blocks.

Before the existing Core approval question, show the selected resource and
Active-to-Inactive change followed by:

> Dependency impact on existing classroom/instructor associations and bookings is unverified. Fusion will validate the update during processing. Successful processing does not independently prove that all dependency effects were preserved. The skill will not cancel bookings, remove associations, or reassign Sets.

Classroom warnings explicitly identify activities, resource associations and future bookings.
Instructor warnings identify activities, future bookings and VILT associations, and state
that no employment-related scheduled processes will run. Use the canonical resource-specific
warning from `scripts/resource_inactivation.py` in the exact preview.

One exact live preview approval covers this warning and status-only load. Decline
or Cancel submits nothing. Inactivation cannot bundle other business-field or material
changes; prepare those as separate maintenance requests. Page selection,
a workbook upload or an earlier
approval does not authorize the current load. Record unknown dependency effects
honestly; never claim that Fusion's acceptance proves their preservation.

## Qualified dependency assessments

Reviewed GET-only providers in `QUALIFIED_PROVIDERS` can establish verified
dependency behavior. Missing or incomplete qualification for any resource instead
requires the explicit warning policy above; verified unsupported usage still blocks.

A qualified provider declares its contract ID, source references, bounded reads
and whether existing usage is supported. Its inspection returns the resource,
target, environment, principal, baseline fingerprint, observation time,
completeness, outcome and preservation baseline. Outcomes are `no_usage`,
`existing_usage`, `blocked`, or `unverified`. Only complete, current, correctly
bound `no_usage`, or `existing_usage` explicitly supported by that contract,
can produce an `eligible` assessment. Dependency uncertainty instead produces the
separate `eligible_with_warning` result above. Caller flags, saved approval files,
metadata writability and hasFutureBookings alone cannot qualify a provider.

Preservation evidence covers bookings, associations, DFF and materials, plus
VILT associations for instructors. Provider qualification must establish the
dependency coverage and server behavior, not just a positive test on an unused
resource. Unknown impact remains explicitly unverified, even when a resource is
allowed to proceed with the warning. Verified unsupported usage is `blocked`.

## Warning and approval

For qualified assessments, show the exact resource, Active-to-Inactive change and dependency findings,
followed by: “Inactivate this resource. Existing bookings, resource associations,
Set ownership, DFF values, materials and VILT accounts will not be automatically
cancelled, removed or reassigned.” Show these findings before Core's final
approval question; they are bound into the same resource proposal and pending
load, not a separate generic approval.

Before recording approval and before crossing the upload boundary, re-read the
resource and re-assess live capabilities and dependencies. Expired evidence,
changed baseline, provider, mapping or dependency findings requires a fresh
preview and approval. Never rebuild or modify Core's captured source to reuse
an approval. Cancel stale sessions before preparing replacements.

Use the existing Data Loader session for a single PATCH attempt. Monitor known
request/content IDs. Verify inactive status and preserved root values, then
compare provider preservation evidence when qualified. A mismatch retains
loader success and requires read-only reconciliation; it never authorizes
another load. Warning-mode readback must still verify status, identity,
Set and unchanged root values. It returns structured dependency preservation
`unverified`, while qualified readback returns `verified` or fails with
`mismatch`/unverified evidence. Successful root verification can complete with
warnings: "Resource inactivated; status and unchanged root values verified.
Dependency impact remains unverified." Carry this limitation through single and
bulk summaries. Never claim DFF/material/booking/association preservation from
the status-only payload or an unavailable dependency read.

## Instructor employment and compatibility

Inactivation retains exact public-person visibility checks but does not require
an ACTIVE employment assignment. The existing workersLov finder retains the
PublicPerson scope and omits the assignment-status restriction for this read.
If the person is not visible, block with that specific visibility failure;
never bypass person security. Reactivation still requires ACTIVE employment.
Do not run an employment-related scheduled process automatically.

Supplier update workbooks add Status Action/Value. Previously delivered supplier
workbooks without those columns remain valid and mean Keep Status. Existing
populated bulk supplier baselines without Status remain editable; refresh the
export to obtain a Status column. New exports include Active/Inactive values.
Clears, Set reassignment, relocation and capacity-reduction restrictions remain.
