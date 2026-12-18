# Topics Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target, profile-option, and security readiness | Confirm the selected environment, shared REST root, every applicable profile option, conditional delegated CAP prerequisite, caller privilege and HCM data-role access, and exact operation capability |
| 2 | Topic identity and runtime values | Resolve Topic identity when existing and exact subtype, Active status, visibility, DFF, and lookup-backed values |
| 3 | Relationship and reference readiness | Resolve Categories, learning, people, criteria, skills, qualifications, media, related materials, and current child state |
| 4 | Graph, impact, and approval readiness | Preserve manager safety, prevent duplicate or cyclic edges, refresh impacts, and bind approval to the exact proposal |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TOP-DEP-EARLY-PREFLIGHT | Signed-in operation access and applicable foundations | Yes | Immediately after intent normalization; final artifact validation before exact approval | Lookup | task behavior contract and task-owned references/access-contract.json and foundation-contract.json | resolve_topic_preflight | Functional grants, object scope, learner audience, HCM person scope and loader access are independent | Proposals may retain unresolved evidence; missing, unverified or unsupported required checks block execution approval; only loader_access assessed under the documented compatibility policy may continue with its warning | Source, evidence time, affected row/scope, status and next action |
| TOP-DEP-PARENT-CREATE | Shared parent create resolution | Yes | Parent create only | Lookup | Maintained source contract and live target metadata | resolve_community_parent_create | Resolve known subtype, Active/Open values and exact deployed create support without self-service fallback | Reuse the active project and retained business inputs; resolve technical checks through owners | Resolved fields, provenance, blockers and preparation-only handoff |
| TOP-DEP-READ-CONTRACT | learningCommunities target read schema | Yes | Identity, validation, proposal, or reconciliation | Satisfied | Supplied raw target Describe confirms the root, finders, attributes, returned links, and readable child surfaces | | Read behavior is known for the described target, but generic Learning Topics labels do not prove subtype | Refresh after target or release change | Root identity, finders, fields, child links, and current-state evidence |
| TOP-DEP-PARENT-WRITE | Topic parent create and update contract | Conditional | Parent create or update | Satisfied | Supplied Describe declares root POST and PATCH; the task behavior contract limits current scope to Active create and update | | Parent create and update are confirmed while root DELETE remains outside supported scope | Select only create or update and retain exact readback | Method, writable fields, persisted identity, and readback route |
| TOP-DEP-PROFILE | Category and Topic Redwood profile option | Conditional | Separately requested Redwood/UI readiness | Lookup | Application Profile Option Foundation route for ORA_WLF_CATG_TOP_REDWOOD_ENABLED | resolve_topic_profile_option | Topic UI readiness requires configured Site and current-session effective Y; REST-only creation does not | Include the exact Site Y change in approval when needed, read it back, then validate intended-role privilege and HCM data-role access | Exact code, current and effective value, Site scope, change-needed result, readback, and timestamp |
| TOP-DEP-SINGLE-CATALOG-PROFILE | Unified Redwood catalog listing profile option | Conditional | Unified catalog listing or CAP-based administration is used | Lookup | Application Profile Option Foundation route for ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD | resolve_topic_profile_option | The option is relevant only for its documented trigger and requires applicable CAP readiness before Site Y | Preserve an already-correct value; otherwise satisfy the delegated CAP prerequisite before proposing the exact change | Exact code, trigger, current and effective value, Site scope, change-needed result, readback, and timestamp |
| TOP-DEP-CAP-READINESS | Applicable Catalog Administration Profiles | Conditional | Unified catalog listing, CAP-based administration, or a CAP reference applies | Lookup | hcm.learning-management.learning-catalog.manage-catalog-administration-profiles supported read workflow | resolve_topic_cap | For basic create, resolve supplied CAP identity and intent; context does not imply association or contributor authorization | Delegate supported CAP reads to the integrated child and obtain intended-administrator access evidence separately | Exact CAP identity, active/processing state, visibility, timestamp and separate authorization evidence |
| TOP-DEP-SEARCH-MODE-PROFILE | Catalog search mode profile option | Conditional | Topic catalog-search behavior is being designed or tuned | Lookup | Application Profile Option Foundation route for ORA_WLF_SS_CATALOG_SEARCH_MODE | resolve_topic_profile_option | Search mode requires a business choice among broader recall, balanced matching, or tighter precision | Preserve the current value unless an exact change is approved; read it back and test representative searches | Exact code, trigger, current and effective value, proposed choice, Site scope, readback, and test evidence |
| TOP-DEP-ACCESS | Topic manage and data access | Yes | Any operation beyond public read | Lookup | Delegate to the task-owned early preflight; functional grants and HCM person-data scope are distinct | resolve_topic_preflight | Read access does not imply manage, manager-scoped, all-items, contribution, or moderation access | Use a caller with the exact operation privilege, HCM data-role access, and data scope | Manage result, HCM data-role result, manager scope, all-items scope, and operation-specific privilege |
| TOP-DEP-RUNTIME-VALUES | Topic subtype and lookup-backed values | Yes | Create or applicable update or child operation | Lookup | Current learningCommunities metadata and LOVs | resolve_topic_runtime_values | Shared-root defaults and meanings cannot distinguish Topic safely | Resolve exact current enabled values before proposal | Subtype, Active status, visibility, and requested child codes |
| TOP-DEP-IDENTITY | Existing Topic identity and current parent state | Conditional | Duplicate review, non-create action, stale-state check, or readback | Lookup | Exact learningCommunities finders and returned item link | resolve_topic_identity | Title is not guaranteed unique and wrong subtype must block | Prefer item ID or number; explicitly select an ambiguous title | Persisted identity, state, item link, and fingerprint |
| TOP-DEP-CATEGORY | Category reference and relationship capability | Conditional | A Category relationship is added, changed, removed, or verified | Lookup | Shared root Category read plus approved registry capability for Category/Topic writes | resolve_topic_category | Category association is post-create unless runtime expressly supports another path | Supply an exact Category and allow standalone Topic if the row is excluded | Category identity, subtype, route, relationship key, dates, and fingerprint |
| TOP-DEP-LEARNING | Catalog learning reference and association capability | Conditional | Learning is added, featured, removed, or verified | Lookup | Confirmed catalog roots plus communityLearningCatalogItems only when the current registry supports the intended write | resolve_topic_catalog_learning | Only supported catalog subtypes may be related and removal affects only the association | Supply exact learning ID or number and intended subtype | Learning identity, subtype, route, relationship key, dates, and fingerprint |
| TOP-DEP-MEMBERSHIP | Membership, group, criteria, and manager safety | Conditional | Membership, pending request, type change, group, reconciliation, or manager operation | Lookup | userAccess and membershipCriteria Describe children plus current registered capability | read_topic_relationships | the task behavior contract requires current membership state, supported method, and at least one manager | Select one supported method and review manager and withdrawal impact | Members, roles, statuses, manager count, criteria or group state, and capability |
| TOP-DEP-FILTERED-LISTS | HCM Filtered Lists provider readiness | Conditional | Worker-assignment or learning-assignment filtered list is selected | Blocked until manually verified | Manual HCM Filtered Lists provider gate from the approved baseline | | No canonical delivered provider skill ID is established | Provide current manual readiness evidence or use another supported selection method | Provider readiness and selected list identity |
| TOP-DEP-SKILLS | Skill or qualification reference and write capability | Conditional | Skill or qualification maintenance is requested | Lookup | Current registered selectors and post-create capability | resolve_topic_skill_qualification | References must be active and accessible and are never learner-profile writes | Supply an exact active reference or exclude the child row | Reference identity, type, route, state, and readback |
| TOP-DEP-CONTRIBUTION | Member contribution capability | Conditional | Contributions are enabled or changed | Lookup | Root contribution field plus current access and capability evidence | resolve_topic_capability | Contribution is distinct from manager access and has learner-facing effect | Review the effect and require exact capability and privilege | Contribution code, capability, privilege, and current value |
| TOP-DEP-MODERATION | Rating or comment moderation capability | Conditional | Moderation is requested | Lookup | learningItemRatingDetails read/update evidence plus current registered moderation capability | resolve_topic_capability | Reading ratings does not authorize edit or deletion; deletion is not proven by Describe | Use only an exact registered action with moderation privilege | Rating identity, action, method, privilege, and readback route |
| TOP-DEP-OPTIONAL-CHILDREN | Media, conversation, related-material, or DFF capability | Conditional | Optional child data is requested | Lookup | Confirmed Describe children and current DFF metadata | resolve_topic_capability | Each optional child must validate and report independently | Exclude an unsupported optional child or resolve its current route | Child type, method, limits, keys, and readback route |
| TOP-DEP-DATALOADER | Data Loader BC REST registration and operation | Yes | Any create or update mutation | Lookup | Current core.data-loader business-object registration, template, component, attribute, subtype-discriminator, and operation metadata | resolve_topic_loader_registration | Taxonomy mapping and REST availability do not prove a current loader registration, Topic subtype mapping, or operation | Correct the learningCommunities registration or use only an explicitly documented Direct REST exception whose loader operation is proven unsupported | Registration discriminator, exact business object, Topic subtype mapping, template, components, attributes, selected operation, and metadata fingerprint |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Every applicable dependency is exact; already-correct options are recorded without dialog; approved profile changes and prerequisite readbacks are complete | Read-only lookups may run; mutation still requires exact approval |
| Child Blocked | A dependency applies to only one Category, learning, membership, skill, media, or moderation row | No for that row; unaffected valid parent and child rows may continue |
| Operation Blocked | A required parent, security, subtype, route, manager-safety, graph, or approval condition is unresolved | No for that operation |
| Not Required | A conditional dependency does not apply | No lookup is needed |

## Task Nodes

Apply the [Run Book handoff contract](../../references/runbook-handoff.md)
when evaluating this resource. For Data Loader, refresh dependencies and
current-state evidence before artifact approval, not on later submission.
Missing execution evidence is a task blocker, not a prohibition on planning
the Run Book. Accepted initiation is in progress; verification continues through
automatic Data Loader status monitoring under the Learning contract. Direct REST exceptions retain
their own immediate pre-write checks and approval.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TOP.CHECK_DEPENDENCIES | decision | 2 | resolve_dependency | ready->TOP.RESOLVE_REFERENCE;not_required->TOP.RESOLVE_REFERENCE;blocked->TOP.HANDLE_ERROR | TOP.VALIDATE_INPUT | stop | Applicable dependencies are evaluated for each selected Topic parent and child row |

## Shared create contract

For parent creation, use the shared executable contract: plain-text summary maps to learningItemDescription (source limit 4000, tighter live limits apply); never write communitySummary. Named IDs, numbers, effective dates and audit attributes are server-generated. Official contributions use Y/N; Topic enablement needs current capability evidence; Categories exclude contributions. A supplied CAP requires administration_context or association intent. Context does not write an association; unsupported requested association blocks full-request readiness. Needs Processing and UI profile absence alone are not REST parent blockers. Authorization delegates to the task-local early preflight: functional access and object scope remain required; loader access alone may be assessed under the documented compatibility policy, with unverified grants disclosed and all other approval gates retained. CAP runtime policy is unchanged. Deployed DFF requirements and complete intended payload are checked before preparation. Creator-manager assignment is attempted after commit and requires separate readback.

See [shared evidence and executable interface](../../references/community-create-contract.md).


## Association add/remove validation route

For existing-parent learning-item or Category-to-Topic/Official association requests, use the
[shared association workflow](../../references/association-workflow.md). Its
strict input excludes parent edits, profile changes, UI setup, dates, memberships
and other child operations. Apply this resource's association rules through that
adapter; unselected parent-create and UI/profile rules are not triggered.
The adapter records source-specific validation evidence before Task Hook preview.
A passed preparation rule means validation passed; upload, approval, process
completion and association readback remain pending and must not be reported as
completed. New rule resources block until their evaluator coverage is added.

## Combined creation

For create-with-associations, follow [the combined contract](../../references/combined-community-create-contract.md) and its task-owned evaluator. Require the complete parent/child request, source-backed LOCAL/PARENT staging mapping, current creation access, exact immutable approval, and separate parent/child readback. No existing-parent manager assertion or automatic fallback applies.

Generated mode requires TopicImportKey LOCAL/PARENT mapping evidence, live template checks and a complete exact-title/subtype baseline. Use only the reviewed project-owned environment-scoped confirmation when the API projection is incomplete; do not manufacture API metadata. Missing loader identity correlation does not independently block preparation.

Supported individual member and manager operations use the dedicated session evaluator in `community_membership_live.py`, following [Community membership workflow](../../references/community-membership-workflow.md). Each operation remains limited to its own source evidence, role safeguards and Data Loader mapping; association rule results cannot substitute for membership validation.

Apply the shared [association target contract](../../references/association-workflow.md#target-format-and-hierarchy-contract) for owner/catalog format mapping, subtype compatibility, qualified title discovery and retained child-content checks. New Self-paced Learning and Category-to-Official requests use disclosed parent-first staging. Unqualified title search requires exact number/ID selection.
