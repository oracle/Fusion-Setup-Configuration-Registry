# Existing Event activities

Accept `Event` as the business activity type and `ORA_EVENT` as the indexed
learning-item facet type. Current selector evidence can return base
`learningItemType=ORA_ELEARNING` with `learningItemTypev2=ORA_EVENT`. Preserve
both fields and classify that exact combination as Event for selection; never
classify it as Self-Paced or change its base storage type. Reject other
conflicting base/facet combinations. Direct normalized activity requests use `type: ORA_EVENT`;
compact workbook Activities use `Learning Item Type: Event`, customer workbooks
use `Item type (optional): Event`, and Changes use `Activity Type: Event`.
A numbered customer-workbook activity can omit its type: infer it only from one
exact numbered match in a complete current specialist selector response.
Title-based intake must retain an explicit supported type.

Use the declared read-only `findItemsToAddToLearningPath` selector with
`ORA_COURSE`, `ORA_ELEARNING` and `ORA_EVENT` filters. Resolve exact title/type
or exact number, retain ID, number, title, type and status, and require complete,
consistent pagination. Absent, ambiguous, inaccessible or unavailable Events
remain unresolved. A facet count alone does not establish item eligibility.
Course owner queries remain Course-only. Do not guess an Event owner endpoint.

Map the selected Event's `learningItemId` to the existing `elearnId` reference
on the Learning Path activities association. Where the current registered
component exposes writable `activitySubType`, use `ORA_EVENT`. Never invent
an `eventId` field or submit Event-definition fields. Event definition codes
such as `ORA_IN_PERSON` and `ORA_WEBINAR` are not substitutes for `ORA_EVENT`
in the Learning Path selector contract.

Support mixed Course, Self-Paced and Event activities when creating a path or
adding a new section. Changes mapping accepts Events for existing sections,
but execution still requires the current operation's complete metadata and
current-graph contract. This extension does not enable a missing existing-section
execution route or activity removal. Stop at those existing blockers.

Retain Core Data Loader preview, approval, registration and payload checks.
Read back the association's exact `elearnId`, parent section and order. Linking
an Event does not create or change its schedule, instructors or enrollments.
Private Person and User Group audience handling remains independent and optional.

Validation: synthetic Event resolution, workbook normalization, sparse child-row
mapping and association readback are covered by `maintainer regression evidence`.
A live Event association still requires an approved target-specific load and
successful readback; local tests are not live acceptance evidence.
