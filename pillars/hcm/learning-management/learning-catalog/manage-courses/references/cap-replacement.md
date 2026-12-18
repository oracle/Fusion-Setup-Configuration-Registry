# Replace a Course Catalog Administration Profile

Use the ordinary Course field-update route for one existing Draft or Active
Public Course, alone or with other supported scalar changes. This changes the
Course's profile association, not the CAP definition, contributors, learner
visibility, lifecycle or activity membership. Existing Private Courses have a
bounded [CAP/visibility contract](private-cap-replacement.md); other mixed changes
remain unsupported for them.

## Intake and preparation

Retain the exact observed Course number/ID and existing `cap_number`. Accept
the destination in `inputs.learningItemCatalogProfileNumber`, or resolve a
unique `cap_name`, or explicitly set `replacement_cap_intent: system_default`.
The last property is distinct from the existing `cap_intent`, which may describe
the current profile. An inherited default setting must never request a move.
Conflicting selectors, blank/null values and ambiguous names block; omission
preserves the current CAP. No new course or profile is created.

`catalog_foundations.collect` invokes `course_cap_replacement.resolve` through
the existing CAP owner's `cap`, `cap_named` and `caps` retrieval adapters before
binding evidence. It retains current `cap_number` and puts the exact destination
number in the sparse-update inputs. Do not substitute the destination into the
current-course access scope.

The field-update snapshot collects exact current and destination CAP responses
through those same declared owner reads, under `cap_replacement`. It requires
target-matched complete retrieval, exact numbers and names. A changed destination
must be Active with root `processingStatus=ORA_PROCESSING_SUCCEEDED`. Unknown, missing or pending custom-profile processing blocks. A verified Active
system-default profile with ORA_EVERYONE visibility and an explicitly returned
null processingStatus uses the active-system-default usability contract; missing
fields, nondefault nulls, pending/error states and inactive profiles still block.
The shared Course state evaluator also accepts custom Contributors only profiles
with successful processing; unknown visibility or default-state flags block.
See [CAP integration](cap-integration.md) for the common state rules.
The Course CAP handler resolves Active profiles; this exception does not convert
null to processing success or certify effective contributor membership. The unchanged-default-CAP exception does not
apply. Current target Describe and loader registration must independently prove
the Course CAP number is writable and mapped for PATCH.

## Access and impact

Require the existing current-Course update permission and data-scope checks.
For the destination, an established all-items privilege suffices unless an
explicit destination denial is present. Otherwise obtain attributable eligibility
from the HCM security owner using the existing assisted owner-evaluation workflow.
Successful profile retrieval or contributor criteria alone do not prove eligibility.
CAP administrator visibility is separate from Course learner visibility.

Store scoped destination findings as `foundations.cap_replacement_access` with
the existing request envelope (`binding`, `checked_at`, `expires_at`),
`owner: hcm-security`, a nonempty `report_reference`, exact `principal`, destination
`cap_number`, `operation: course_cap_replacement`, and `decision: allow|deny`.
The report must establish the principal's effective permission to associate this
Course with that profile, including default-profile or contributor scope as
applicable. Never manufacture an allow finding; unresolved owner access blocks.
Invalid supplied findings and explicit denials block even all-items users and
same-CAP no-ops.
The field snapshot retains these findings and current-Course access observations;
changed requests invalidate their envelopes.

Keep existing complete metrics, membership, usage and change-request checks.
CAP/visibility-only changes use their source-backed administrative contract.
For other learner-impacting fields, nonzero impact requires field-specific
`field_impact` findings. Required reconciliation remains blocked by
LC-RECONCILE. Do not alter offerings, SPLs, assignments or history implicitly.

## No-op, approval and verification

Before staging a workbook or opening Core, call
`course_field_update.no_change_result(request, evidence)`. A fresh, exact,
authorized baseline already using the requested CAP returns `state: no_changes`;
report "CAP already set" and submit nothing. The runner also checks this before
opening Core. If other fields change, omit the redundant CAP field and continue
the normal sparse update. Invalid or stale no-change evidence blocks.

For a real update, display the runner's `course_update_summary`, including current
and destination CAP names/numbers and other before/after field values, immediately
before Core's unchanged approval preview. Both refer to the same live session and
captured fields. Collect Core's single approval; never add another approval or
modify the Core preview. Keep the existing effective-date policy.

On requested verification, the existing field readback compares the approved
destination CAP and other changed fields, independently checks unchanged fields
and membership, and retains the same receipt. Loss of read access or mismatched
CAP is unverified/ISSUES even if the load succeeded. Resume authorized readback;
never replay the PATCH automatically.

## Evidence and acceptance

[Oracle's current setup guidance](https://docs.oracle.com/en/cloud/saas/talent-management/ladqa/how-do-i-set-up-unified-learning-catalog-administration-and-access-control.html)
documents reassociating existing Courses with catalog profiles. Its HDL V3
example is business-behavior evidence, not certification of FSCR's ADF REST Data
Loader route. This implementation is offline-tested; target-specific mapping,
access and live acceptance remain required through the existing project workflow.

## Administrative effects

CAP/visibility-only updates do not require manually asserted assignment reconciliation.
They retain current identity, access, mapping, membership and pending-change checks.
Compare learner configuration separately from administration relationships; the
CAP handler may create the destination administration relationship. See the
[source contract and controlled acceptance route](course-access-effects.md).
