# Topics: implementation and acceptance contract

Reviewed 2026-10-05 against Topic requirements
and Learning Catalog Setup requirements v10 §7.
Read [shared readiness and source differences](../../references/community-end-to-end-readiness.md)
before implementing a missing operation. Runtime validation remains owned by the
task's `ora-resource/` tables and declared routes.

## Business intake and proposal

Identify parent CRUD, Category association, catalog learning, membership,
contributions, skills, media or rating intent. Require a user title for creation;
resolve existing targets by ID/number or selected exact title. Retain
ORA_TOPIC_COMMUNITY, independently of words occurring in the title.

| Scope | Capture | Proposal and verification |
|---|---|---|
| Parent | Title, optional summary, visibility, dates | Active creation, generated/defaulted provenance and expected creator-manager assignment |
| Category associations | Zero or more Category references, stable row IDs and operation | Standalone Topic is valid; association follows verified creation and Category/Topic relationship flow |
| Catalog learning | ID/number/title, action and association dates | Resolve current selector-supported self-paced learning, events, courses or learning paths; keep dates separate from parent dates |
| Membership | Person/file/criteria method, role/status, evaluation and withdrawal | Inherit applicable Official membership behavior while preserving Topic access and target capability checks |
| Contributions | Explicit enable/disable choice | Topic contributions establishes intended support; current metadata and deployment evidence must confirm writable behavior |
| Skills/qualifications | Exact active accessible references | Post-create only; associations aid discovery and do not award learner-profile achievements |
| Media/materials/conversations/DFF | Only requested or tenant-required fields | Independent capability, limits, processing, visibility and readback for each child |
| Ratings/comments | Read or exact moderation action and target rating | WLF_MODERATE_ADMIN_GENERATED_LEARNING_PRIV plus item access; read access never implies moderation |

Keep the relationship graph explicit: Category -> Topic and Topic -> learning.
A Category is not Topic catalog learning; a Topic cannot be its own child.
Reject cycles and duplicate edges. A repeated input edge may be a disclosed
No-op/duplicate; it must never become a second mutation. Removing one edge
preserves the underlying item and its other parent relationships.

For membership rules read the
[Official membership contract](../../manage-official-communities/references/end-to-end-contract.md#membership-state-and-group-behavior).
Redwood Community Management requirements §18 adds an acceptance case: bookmarking an Open Topic can add
the person to Topic membership. Treat this as a learner-facing product effect,
not authorization for this skill to bookmark or grant memberships. Re-read
actual membership before making decisions from previously observed counts.

Topic ratings and requirements §19 add Topic ratings only. Category rating support must not
be inferred from the SDD's broader wording. Contribution enablement grants
eligible members the ability to add learning; it does not grant management rights.

## Requirement coverage

Requirements rule numbers refer to §7 Skill Requirements and Rules.

| Rules | Contract owner | End-to-end evidence still required |
|---|---|---|
| 1–6, 15 | Input/default/design tables and parent resolver | Active subtype, summary/visibility/date mappings, optional-child isolation, manager readback and duplicate warning |
| 7–8, 16 | Category lookup and graph-design rules | Post-create Category flow, many-to-many links, no self/cycle/wrong subtype and relationship-only removal |
| 9–10 | Catalog selector/capability and relationship rules | Exact add/update/remove mapping, supported item types and association dates |
| 11 | Skill/qualification lookup and design rules | Active references, post-create write/readback; no inferred learner-profile update |
| 12 | Membership dependency/design rules | Parent-bound roles/statuses, one-manager minimum, groups and async outcomes |
| 13–14 | Contribution/moderation design rules | Deployed Topic contribution capability, operation privileges and rating readback |

## Acceptance evidence required

| Case | Synthetic exercise | Pass evidence |
|---|---|---|
| TOP-AT-01 | Create Topic and add learning without a title | Ask for title; no fabricated identity or write |
| TOP-AT-02 | Create with summary, dates, media, DFF and material rows | Approved artifact, Active parent/manager and independent verified child results |
| TOP-AT-03 | ID/number/unique title, ambiguous title, wrong subtype | Exact Topic identity or row-specific block |
| TOP-AT-04 | Two Category links and two learning rows; feature/remove one | Parent-specific keys and dates; unaffected items/links survive; self/duplicate/cycle requests rejected |
| TOP-AT-05 | Skills plus members and contributions | Post-create ordering, active references, minimum manager and target-confirmed contribution effect |
| TOP-AT-06 | Rating action with/without moderation privilege; lifecycle request | Read remains scoped; denied moderation and excluded lifecycle do not execute |
| TOP-AT-07 | Standalone valid row, missing title, inaccessible Category, self/duplicate learning | Stable IDs, explicit correction/exclusion, valid independent rows and partial outcomes |
| TOP-AT-08 | Changed parent/managers/relationship after approval | Observed changes invalidate affected approval; disclose unsupported loader concurrency protection |

Current status: guidance and bounded parent-create preparation exist, including
a runtime gate for Topic contributions. This review ran no live acceptance.
Category/learning relationships, membership, skills, media/DFF and moderation
remain conditional on exact adapters and target evidence. Done product stories
do not establish complete FSCR automation.

## Source-confirmed implementation constraints — 2026-10-05

Apply the [current ADE/Redwood findings](../../references/community-operation-contract.md)
and [grouped feasibility](../../references/community-grouped-feasibility.md).
These refine implementation requirements; they do not authorize an undeclared
live adapter.

- Verify parent and creator-manager independently; after-commit manager failure
  must produce partial/failed verification rather than full success.
- Bind each child to its full parent ancestry and metadata-resolved key. Root
  membershipCriteria and memberGroup/child/membershipCriteria are distinct.
- Direct criteria uses membershipType. Existing userAccess type changes are
  limited to regular ↔ required; create manager roles separately.
- Use resource-specific soft withdrawal/inactivation; DELETE is disabled on
  userAccess, criteria and memberGroup in the inspected binding.
- Validate processingRule enums. Continuous/AUTOMATIC requires an explicit
  withdrawOnProcessing choice; internal Y/N is not the external processing enum.
- Group afterCommit submits processing but logs failures. Require terminal
  person-level outcomes and resolve the explicit process-action/job contract
  before claiming group reconciliation support.
- Verify target permissions and stale-state behavior even though this ADE
  snapshot enforces community checks and last-manager protection.
