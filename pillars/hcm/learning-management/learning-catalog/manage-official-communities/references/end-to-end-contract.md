# Official Communities: implementation and acceptance contract

Reviewed 2026-10-05 against Official Community requirements,
Learning Catalog Setup requirements v10 §5,
and the underlying Redwood Community Management requirements/SDD in the
[shared source review and readiness backlog](../../references/community-end-to-end-readiness.md).
Runtime rules belong in `ora-resource/`; this reference details business intake,
source reconciliation and evidence needed to finish implementation.

## Business intake and proposal

Select create, retrieve, update, catalog, membership/group, assignment or rating
intent. Require a user-provided title for create; otherwise resolve the exact
Official Community. Use ORA_OFFICIAL_COMMUNITY explicitly through the parent
resolver; omitted subtype may create a different community type.

| Scope | Capture | Required disclosure |
|---|---|---|
| Parent | Title, summary intent, visibility, featured dates, contributions | Active creation, initial manager, generated/defaulted values and learner impact |
| Summary | User text, permitted generation, or current optional-field evidence | Requirements require Summary by default in Redwood; REST plain description support alone does not establish UI parity |
| Catalog | Learning ID/number/title, add/remove/feature, association dates | Current selector types only; removal preserves the underlying learning |
| Membership/groups | Role, one method, exact people/criteria, evaluation and withdrawal | Required-member assignment effects, soft removal, legacy destinations and async processing |
| Assignments | Community catalog item, required-member audience, timing and evaluation | Separate operation and owner; assignment submission is not completed processing |
| Optional children | Media, materials, DFF, translations, skills/qualifications, conversations | Each requested child remains visible; skills/qualifications wait for verified parent creation |
| Ratings/comments | Exact rating, intended read/edit/delete and privilege evidence | Moderation requires WLF_MODERATE_ADMIN_GENERATED_LEARNING_PRIV and item access |

For requested Redwood UI readiness, discover both community and Category/Topic
controls through the foundation provider; the deployed Redwood Community Management design requires
both at Y. Missing controls are not synthesized. UI absence alone remains outside
the established basic REST-create gate. Applicable CAP readiness precedes a
unified-listing change; CAP administration context never becomes an invented
parent association.

## Membership state and group behavior

Sources: Redwood Community Management requirements §5.0–5.5, SDD §5, Community group processing. Categories/Topics reuse only
the applicable behavior under their own subtype, access and capability contracts.

| Operation | Preconditions and semantics | Verify |
|---|---|---|
| Add Person | Unique active person ID after name/number/email resolution; show existing manager/member roles | Exact new role record under selected parent; do not collapse legitimate multiple roles into one person row |
| File selection | One runtime-template CSV per add flow; isolate blank, malformed, duplicate, unresolved or inaccessible rows | File receipt plus every resolved/failed row; do not label upload completion as membership completion |
| Criteria selection | One method: worker/learning filtered list, analysis, user group, hierarchy or directs; required operation/method privileges | Resolved source, evaluation choice, withdrawal setting and individual expansion outcomes |
| Change method | Clear staged people/file/criteria or cancel that flow first | Revised proposal does not retain hidden selections from the old method |
| Change required/voluntary | Eligible active member rows only; already-matching rows unchanged | Changed and No-op rows separately; disclose assignment impact |
| Approve Closed request | Pending-only compatible selection | Active voluntary membership and pending-count reduction |
| Reject Closed request | Pending-only compatible selection | Request absent from active/pending list; retained status verified where available |
| Remove individual | Functional soft removal/admin override, never raw deletion | Withdrawn/retained record and no silent reappearance on future reconciliation |
| Remove manager | Complete current manager set; apply all intended changes together | At least one active manager remains, including for bulk/group effects |
| Once criteria | Initial expansion only; no ongoing withdrawal | Later source changes do not silently alter the static member set |
| Continuous criteria | Confirm supported evaluation and withdrawal behavior | Add/update/remove deltas; distinguish submitted, processing, partial and terminal outcomes |
| Edit group | Group Type is read-only; edit supported evaluation and withdrawal only | Settings and all retained legacy destinations survive |
| Reconcile group | Continuous criteria group only; file-only and person-only groups ineligible | Accepted process then final deltas; manual removal exclusions preserved |
| Remove group | Preview all affected memberships and assignments, check manager minimum | Group inactive and affected memberships withdrawn; no claim of hard deletion |

Legacy group rules: individual-only event assignments have no group actions;
file-only groups allow removal; groups with at least one criteria destination
allow applicable edit/removal and Continuous-only reconciliation. Preserve the
existing name and every heterogeneous destination. A supported destination
removal may not remove the last destination. New Redwood file/criteria groups
use one destination; do not flatten historical groups to match this shape.

Counts reflect active roles. Pending requests are separate, shown for Closed
visibility; withdrawn records are excluded from the active list. A manager only
counts as a member when a separate voluntary/required membership exists. Preserve
multiple role rows, paginate completely and report incomplete counts as incomplete.
The underlying requirements' contradictory 'manager count always 1' wording is not a cap
on managers; the safety invariant is at least one.

## Assignment operations

Source: Redwood Community Management requirements §6.1–6.3. Required-learning management needs
WLF_MANAGE_LEARNING_COMMUNITY_REQUIRED_LEARNING; reading assignment results uses
its separate view/data privileges. These names are source mappings, not a grant
assertion. The current foundation contract still blocks assignment execution
without a supported task-local owner route.

| Action | Business fields and restrictions | Completion evidence |
|---|---|---|
| Assign | Learning already in this community catalog; start date, due-date rule with number/unit, learner note and required-member evaluation | Correct community attribution, submitted profile and member-level processing/readback |
| Continuous evaluation | Capture stop-date/duration, new-member due-date rule and processing frequency when required by runtime | Effective settings and later member-processing behavior |
| Once evaluation | Omit continuous-only controls | One-time expansion; no hidden ongoing evaluation |
| Edit profile | Select exact community profile; only learner note and audience evaluation are editable in the cited flow | Old/new editable fields; unchanged start/due-date context; unchanged request is No-op |
| Cancel profile | Exact profile, required reason code/outcome status and optional comments; preview incomplete-assignment withdrawal | Cancellation receipt, terminal canceled profile and assignment outcomes; completed assignments preserved |

The SDD suggests learningAssignmentProfiles attributionType ORA_COMMUNITY and
attributionId equal to the parent learningItemId. It does not supply a complete
approved serializer, cancellation action or poller. Do not fill those gaps with
guessed requests or reinterpret catalog association removal as assignment cancel.

## Requirement and acceptance coverage

| Requirements §5 rules | Owner/implementation evidence |
|---|---|
| 1–7, 21 | Parent resolver plus input/default/design tables; UI-summary parity and creator-manager verification remain separate |
| 8 | Active-reference lookup and post-create skill/qualification contract |
| 9–11 | Scoped identity/catalog lookup, selected subtype, exact association/date/removal capability |
| 12–18 | Membership tables above and task design gates; exact method/state adapters and async verification remain prerequisites |
| 19 | Assignment owner contract, permitted fields, effects and separate access checks |
| 20 | Rating-specific access, capability and readback |

| Case | Synthetic exercise | Required pass evidence |
|---|---|---|
| OCM-AT-01 | Create with no title | Ask for user title; no fabricated identity/write |
| OCM-AT-02 | Summary generation, defaults, dates, assets, DFF and materials | Approved exact artifact; parent Active and manager readback; all requested child outcomes; disclose UI-parity gaps |
| OCM-AT-03 | Exact/ambiguous/missing identity and wrong subtype | One selected Official Community or precise block |
| OCM-AT-04 | Two learning adds, featured dates and relationship removal | Current selector, no duplicate write, correct dates and underlying learning preserved |
| OCM-AT-05 | All selection methods, pending actions, type changes, groups and removal | Method privileges; last manager retained; Once/Continuous and legacy criteria behavior; soft-removal exclusion |
| OCM-AT-06 | Assign/edit/cancel and rating moderation | Supported fields/privileges, impact approval and processing/readback; unavailable adapter blocks the operation |
| OCM-AT-07 | Mixed parents with ambiguous learning and unknown CSV person | Stable rows; revised included set; independent parent/child results without hidden failures |
| OCM-AT-08 | Parent/manager/relationship changes after approval | Observed changes invalidate affected approval; loader concurrency limitation retained as a gap |

No live acceptance ran in this authoring review. Parent-create preparation is
implemented; full requested scope is not ready merely because the parent is.
Use the shared capability backlog and per-case evidence to distinguish authored
rules, implemented adapters and target-verified behavior.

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
