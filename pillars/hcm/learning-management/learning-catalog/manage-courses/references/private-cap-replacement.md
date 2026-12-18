# Private Course CAP and visibility maintenance

Use the normal [Core session](session-workflow.md) for Draft/Active Private Course
CAP replacement and explicit PUBLIC/PRIVATE visibility changes. The empty registry
gate has been replaced by the reviewed [access effects contract](course-access-effects.md)
and its declared controlled acceptance route. Source expectations are not live
acceptance and must never be reported as independently verified audience effects.

After the exact Course read, accept CAP and/or visibility plus identity/effective-date
controls. Other Private field edits and actual audience management remain outside
this repair. Do not interpret an existing Private Course as a request to manage its
audience. Preserve exact current-Course and destination-CAP permissions, usable CAP
state, metadata/mapping checks, effective-date context and Core's single approval.
The metadata fingerprint and expected effects are bound to the pending session.
Known changes invalidate that session; never change evidence to rescue an approval.

Default-to-custom, custom-to-custom and custom-to-default use the CAP owner resolver.
A same-CAP request returns no_changes after fresh identity, authorization and date
checks; it never uploads or submits. CAP/visibility-only changes do not require a
manually supplied assignment-reconciliation decision. Membership, usage, pending
change requests and readable fields are still checked. General learner-impacting
field edits retain their separate impact and reconciliation rules.

CAP replacement can create an administration relationship. Compare learner audience
configuration separately from CAP administration records. Switching visibility to
PUBLIC explicitly deactivates related audiences; switching to PRIVATE does not
imply that audiences are created or reactivated. Preview these effects and preserve
unrelated Course fields and child configuration. Verify Course state independently
of loader processing. Controlled UI observations establish audience effects where
REST does not expose them; ordinary readback reports those effects as unverified
unless such receipt-bound observations were actually collected.

See [controlled acceptance](course-access-effects.md#controlled-acceptance-route)
for the selected read-only UI step. No direct REST/browser write fallback, second
approval layer, automatic retry or qualification pass flag is provided.
