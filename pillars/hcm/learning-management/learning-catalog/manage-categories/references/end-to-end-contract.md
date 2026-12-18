# Categories: implementation and acceptance contract

Reviewed 2026-10-05 against Category requirements
and Learning Catalog Setup requirements v10 §6.
Read [shared readiness and source differences](../../references/community-end-to-end-readiness.md)
before implementing a missing operation. The owning `ora-resource/` tables enforce
runtime rules; this reference supplies intake detail, traceability and completion criteria.

## Business intake and proposal

Identify create, retrieve, update, add/remove Topic, change association dates or
membership intent. Create needs the user's title; other operations need an exact
Category ID/number or a disambiguated title. Do not ask users for technical subtype
codes. Explicitly retain ORA_CATEGORY_COMMUNITY through the established resolver.

| Scope | Capture | Proposal and verification |
|---|---|---|
| Parent | User title, optional summary, visibility, optional featured dates | Show generated text provenance, confirmed Open default, Active-on-create and expected creator-manager relationship |
| Featured dates | Separate parent and relationship start/end | End requires start; start <= end; omitted dates mean not featured; record time interpretation |
| Topic rows | Stable parent/child row IDs, add/update/remove, Topic reference and association dates | Resolve accessible ORA_TOPIC_COMMUNITY; duplicate key is Category plus Topic, not Topic alone |
| Managers | Exact person selection and intended add/remove | Managers use Person method; post-operation active-manager set must remain nonempty |
| Members | Required/voluntary, one selection method, references, Once/Continuous and withdrawal | Require an explicit membership role; disclose Continuous/Yes defaults for omitted criteria settings |
| Branding/DFF | Requested image and supplied/required segments | Validate runtime asset constraints; required DFF blocks parent; requested optional child stays visible until resolved or explicitly excluded |

A Topic in another Category remains eligible. Removal changes only the selected
Category association; it never deletes the Topic or its other associations.
Readback must identify the exact Category, Topic and relationship, including dates.
Category membership follows the updated Redwood Community Management behavior described in the
[Official membership contract](../../manage-official-communities/references/end-to-end-contract.md#membership-state-and-group-behavior),
subject to Category-specific capability and access checks. Do not inherit Official
privileges merely because the endpoint is shared.

Membership export is a separate read capability, not FSM CSV export/import.
Categories and Topics §5 describes individual resolved members, including those expanded from
criteria: name, person number, work email, required/voluntary type and date added
when available. Reconcile pagination and active-status counts; a group/criteria row
or processing receipt is not evidence of all member outcomes. Export only through
an established authorized route and obey project data restrictions.

## Requirement coverage

Requirements rule numbers below refer to §6 Skill Requirements and Rules.

| Rules | Contract owner | End-to-end evidence still required |
|---|---|---|
| 1, 6, 15 | Input/design tables and shared parent resolver | Correct subtype and Active result; same-title records handled without invented uniqueness |
| 2–5 | Input/default/asset lookup tables | Approved generated summary, runtime visibility/date behavior and independent image processing |
| 7, 10–13 | Dependency/design/membership lookup tables | Initial manager readback; method-specific access, active/pending transitions, group and export outcomes |
| 8–9 | Topic lookup/capability/design tables | Exact add/feature/remove mapping and parent-specific relationship readback |
| 14 | Unsupported-operation input/design/error rules | Refusal of direct learning, skills, contributions and self-service conversations |

## Acceptance evidence required

| Case | Synthetic exercise | Pass evidence |
|---|---|---|
| CAT-AT-01 | Create with no title | Ask for title; no derived identity or write |
| CAT-AT-02 | Create with optional summary, visibility, featured dates and image | Exact approved artifact; Active Category plus initial manager; each optional child outcome |
| CAT-AT-03 | Resolve ID/number, unique/duplicate title and wrong subtype | Exact selected identity; ambiguity and wrong subtype blocked |
| CAT-AT-04 | Add same Topic to two Categories; feature/remove only one link | Both adds allowed, same-parent duplicate blocked/no-op; other Category and Topic survive removal |
| CAT-AT-05 | Person/file/criteria membership, pending action and last-manager removal | Supported methods and statuses; complete manager check; async member results rather than submission-only success |
| CAT-AT-06 | Direct learning, skills, contributions, Draft and lifecycle requests | No excluded action executes; Topic-only work redirects explicitly |
| CAT-AT-07 | Four parents: valid, missing title, invalid dates, ambiguous Topic | Stable IDs, corrected/excluded rows in revised approval; partial child results remain visible |
| CAT-AT-08 | Change parent/managers/association after approval | Affected action skipped when change is observed; record loader concurrency limitation separately |

Current status: authored guidance and bounded parent-create preparation exist.
No live case was executed in this authoring review. Relationship, membership,
asset and DFF writes require operation-specific mapping and runtime evidence;
the shared parent helper does not implement them. Resolve the shared backlog
before claiming this skill complete end to end.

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
