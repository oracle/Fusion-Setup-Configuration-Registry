# Profile Configuration Rules

> For FSM imports, [existing-record policy](fsm-existing-record-policy.md) governs duplicate-only checks and reporting: no duplicate-check exports, REST failures are advisory, and users may continue with existing records or optionally remove them. Older duplicate-only blocking rules in this resource are superseded; required payload/provider checks and non-FSM contracts still apply.


## Category and Scope

Resolve the requested target against the exact Profiles V2 seeded type mapping
in [Oracle Profile Configuration Scope](oracle-profile-configuration-scope.md).
Do not propose or import a new custom parent profile type: only the eight seeded
types in that mapping are visible in Profiles V2. UI visibility does not grant
operation support, so confirm the requested type-and-operation combination from
the provider or FSM contract before preview or execution.

Person profile types define worker and non-worker profile data. Model profiles
define Job, Position, Organization, and Prerequisite structures; use only
Job-to-Job, Position-to-Position, and Organization-to-Organization associations.
Person content sections may be added from predefined templates only where the
operation is confirmed as supported. A supported non-Person content section is
instead based on its corresponding active Person section.

For every supported seeded profile type other than Person, require one
corresponding active Person content section before the target section can be
configured. The relationship is unique within the target profile type: the
same Person section can support one section in Job and one in Position, for
example, but not two Job sections. The skill owns dependency discovery and
disclosure. If the Person section is absent, ask for explicit approval to add
that prerequisite to scope. After approval, collect the Person-section details
separately, complete one Person-only FSM preparation, final package approval,
submission, and exact readback cycle, and only then collect and prepare the
dependent model section. The skill does not hand-build FSM rows or bypass FSM
ordering and uniqueness controls. Scope approval does not replace Core Data
Loader's final approval for either immutable package.

## Exact Duplicate Handling

Apply [FSM existing-record policy](fsm-existing-record-policy.md). Do not export
for duplicate detection. Efficient supported REST findings and failures are
advisory. Offer continuing with the whole ZIP or optionally removing selected
existing records; disclose possible unchanged/update effects in normal approval.
Required owner and parent identities remain independently validated.

## Content, Subscribers, and Ratings

Create a Person content section only from a resolved predefined template. Create
a supported non-Person content section only from a resolved corresponding active
Person section. Preserve the leading attribute after creation. Configure
Person subscriber attributes only when the property is Summary or Detail, never Hide.
Model profiles do not support subscribers: skip discovery and selection, reject
explicit subscriber or synchronization configuration, and require zero model
assignment, subscriber-property and subscriber-property translation rows.
Create each requested Person section-to-subscriber assignment through one exact
`ORA_HRT_PROFILE_TYPE_CONTENT_SOURCE` relationship. Subscriber-property rows
configure that assignment but never create it, so reject an archive whose
property rows have no exact content-source parent.
Content library, item catalogs, value sets, flexfields, and rating models are
prerequisites, not outputs.

For Person Profile Talent Ratings, configure delivered ratings or create at most
five custom ratings from an existing rating model. A custom rating cannot be
deleted; make it inactive instead. Its employee/manager access requires a
separate Content Section Access assignment. Manager-facing ratings and skills
require read-only verification of `ORA_HCM_VBCS_PWA_ENABLED=Y` and
`HRC_ELASTIC_SEARCH_ENABLED=Y`.

## Access and Synchronization

Content Section Access applies to person profiles. Resolve only predefined or
custom job/abstract roles and View, Edit, or Report access; Edit includes View
and Report. Role mapping grants data security, while regeneration remains an
external handoff.

Do not enable job-to-position synchronization by default. An explicit request
requires a current-state lookup, an impact warning for add/update/delete effects,
and separate approval; this skill never runs it.

## Sources

- [Profile Management Components](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/profile-management-components-how-they-work-together.html)
- [Talent Profiles](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/talent-profiles.html)
- [Model Profile Types](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/model-profiletypes.html)
- [Model Profile Content Sections](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/model-profile-content-sections.html)
- [Profile Talent Ratings](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/profile-talent-ratings.html)
- [Talent Ratings Templates](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/talent-ratings-templates.html)
- [Content Section Access](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/content-section-access.html)
- [Synchronization Rules](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/rules-for-synchronization.html)
