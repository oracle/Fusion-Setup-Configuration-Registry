# Audience reference identity in profile edits

## Parent updates and audience additions are different paths

A successful root-only renewal PATCH establishes that root update for its
captured fields. It does not establish that the loader can POST a criteria child.
When comparing trials, inspect their actual task scope, root/child sections,
terminal counts, object-level diagnostics and independent saved-value readback.
Keep saved configuration separate from learner-rule and future-cycle outcomes.

## Preserve the resolved reference ID

For Person, Direct reports, Org and existing User Group additions, the owner
observation contains two distinct values:

- `assignmentProfileCriteriaTypeNumber`: the exact business number, preserved
  as text, including leading zeros.
- `assignmentProfileCriteriaTypeId`: the independently resolved person/group ID.
  It must be a positive, lossless decimal identity, not a copy of the number.

`lifecycle_rules.addition_payload` previously selected just one field from an
owner observation. Its number-based branch silently discarded the resolved ID.
The fix retains both and rejects absent, null, Boolean, floating-point or invalid
reference IDs. `profile_edit_loader.qualify` repeats the completeness check on
the captured source. Saved-value verification compares the resolved reference
ID as well as the business number, so a matching number cannot hide a missing or
different stored reference ID. Existing mocks that supplied only a business number could
not catch this defect; regression cases now model the complete owner result.

Do not supply `assignmentProfileCriteriaId` on these POSTs. That is the generated
identity of the new criterion itself, not the manager/person/group being selected.
Existing criterion IDs remain necessary for selected removals.

## Strings, numbers, clears and omissions

Keep loader source values separate from JSON emitted by the server. On the
inspected target, the reference ID's current REST Describe is `type: string`,
`format: BigInt`, and its loader attribute is `ORA_VARCHAR`. Decimal text is
therefore appropriate; forcing a float or JavaScript number risks precision
loss and does not repair a missing reference. The owner ID remains decimal text
through Core capture and DAT serialization. Other reference methods retain their
existing qualified shapes; no blanket numeric-type conversion is introduced.

An omitted field preserves its existing value. An intentional Python `None`
clear becomes Core's `#NULL` source marker. Literal text `null` is not that
marker, and a required reference ID cannot be cleared. Do not add clears or
coerce business numbers to integers to investigate a `Not Found` response.

## Evidence limits

A read-only comparison can confirm that the returned parent and criteria GETs,
pinned-version and `/latest` GET-only batches, framework variants and dated
context resolve. The diagnostic must check the expected part IDs, returned
profile identity, child collection envelope and nested payload errors; an
HTTP-200 outer envelope and dictionary-shaped payload are insufficient. The
earlier diagnostic omitted those per-part checks, so its summary alone was
weak counterevidence. Its corrected observations expose these facts without
returning raw profile, learner or error payloads.

Even a successful lookup comparison does not capture the loader's actual per-part POST URL,
prove child-write access or identify the server's internal reference lookup.
Likewise, a captured workbook/row reconstruction is not the historical wire
JSON after the server's metadata transformation. State when an original uploaded
archive or attributable per-part request/response is unavailable.

An audience child `Not Found` error with an omitted resolved ID is consistent
with this serialization defect, but does not alone prove its server-side cause.
Require a corrected, freshly approved live load and independent readback before
claiming the runtime issue is fixed. Do not reintroduce an enclosure-only blocker,
switch execution routes, change shared registration, or replay a failed load.

## Oracle contract

Rechecked 18 November 2026: the [HCM readiness index](https://docs.oracle.com/en/cloud/saas/readiness/hcm-all.html)
lists Learning and Development 26D. The current cumulative
[criteria POST contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-child-learningassignmentprofilecriteria-post.html)
declares `assignmentProfileCriteriaTypeId` required and the business number as a
separate string. Its public ID representation is integer/int64; the inspected
target Describe instead exposes string/BigInt. Preserve that distinction and
use current target metadata for serialization, rather than inferring a client
type defect from the public representation alone.
