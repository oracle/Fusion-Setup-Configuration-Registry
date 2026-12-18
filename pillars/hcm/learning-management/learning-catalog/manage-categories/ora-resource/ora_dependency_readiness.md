# Categories Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Profile-option triggers and current values | Determine whether unified listing/CAP administration or search design applies; read every applicable current effective option value through the Application Profile Option Foundation capability |
| 2 | Profile prerequisites, decisions, and readback | Record correct options as satisfied and omit them from the user dialog; require applicable CAP readiness; bind each proposed change to exact approval and verify readback |
| 3 | Environment, Redwood feature, and access | Require ORA_WLF_CATG_TOP_REDWOOD_ENABLED at Site Y, then confirm Learning administrator view/manage privilege, related Category/Topic privileges, HCM data-role access, and manager or all-items access |
| 4 | Category identity and field values | Resolve one Category subtype plus current Active and visibility values; resolve an existing Category when required |
| 5 | Parent state and manager safety | Read current parent, manager set, Topic relationships, last-modified evidence, and a normalized fingerprint |
| 6 | Child references and capability | Resolve each Topic, person, membership source, asset, and DFF; verify the exact registered child-write capability before proposing it as executable |
| 7 | Preview and approval | Produce an immutable versioned proposal with stable row IDs, every applicable profile-option change, and an exact fingerprint |
| 8 | Parent-first execution and verification | Reread profile and Category state, execute each approved parent once, then eligible children, and read back every attempt independently |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CAT-DEP-EARLY-PREFLIGHT | Signed-in operation access and applicable foundations | Yes | Immediately after intent normalization; final artifact validation before exact approval | Lookup | task behavior contract and task-owned references/access-contract.json and foundation-contract.json | resolve_category_preflight | Functional grants, object scope, learner audience, HCM person scope and loader access are independent | Proposals may retain unresolved evidence; missing, unverified or unsupported required checks block execution approval; only loader_access assessed under the documented compatibility policy may continue with its warning | Source, evidence time, affected row/scope, status and next action |
| CAT-DEP-PARENT-CREATE | Shared parent create resolution | Yes | Parent create only | Lookup | Maintained source contract and live target metadata | resolve_community_parent_create | Resolve known subtype, Active/Open values and exact deployed create support without self-service fallback | Reuse the active project and retained business inputs; resolve technical checks through owners | Resolved fields, provenance, blockers and preparation-only handoff |
| CAT-DEP-PROFILE | Category and Topic Redwood profile option | Conditional | Separately requested Redwood/UI readiness | Lookup | Application Profile Option Foundation capability for ORA_WLF_CATG_TOP_REDWOOD_ENABLED | resolve_category_profile_option | the task behavior contract requires Site Y for Category management | Record Site Y as satisfied and omit it from dialog; otherwise include the exact Site Y change in approval, route it through the governed provider, read it back, and then validate privileges/data-role access | Current effective value, level, proposed change when needed, approval/readback evidence, and lookup timestamp |
| CAT-DEP-SINGLE-CATALOG | Unified Redwood catalog listing profile option | Conditional | Categories are managed through unified catalog listing or CAP-based administration | Lookup | Application Profile Option Foundation capability for ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD | resolve_single_catalog_listing_profile | the task behavior contract requires applicable CAPs before this option is set to Site Y | Use the integrated CAP child read workflow for applicable CAP evidence; its creation and approval policy remain unchanged; then approve, route, and read back Site Y when needed | Trigger, current effective value, CAP readiness, proposed Site Y change, approval, readback, and access-test evidence |
| CAT-DEP-CAP | Applicable Catalog Administration Profiles | Conditional | CAT-DEP-SINGLE-CATALOG applies | Verify | Separate Catalog Administration Profile scope and read-only current-state evidence | verify_category_catalog_profile_prerequisite | Applicable CAPs must be created or validated before enabling unified listing | Complete the separate CAP work or supply exact current validation evidence; do not create or update a CAP in this task | CAP identity, applicability, validation state, intended administrator, and evidence timestamp |
| CAT-DEP-SEARCH-MODE | Self-service catalog search mode | Conditional | Category catalog-search behavior is being designed or tuned | Lookup | Application Profile Option Foundation capability for ORA_WLF_SS_CATALOG_SEARCH_MODE | resolve_category_search_mode_profile | the task behavior contract requires an explicit broader-recall, balanced, or tighter-precision decision and preserves the current value otherwise | Omit a correct retained value from dialog; otherwise approve an exact change, read it back, and test representative searches | Trigger, current effective value, approved search intent/value, readback, and representative-search results |
| CAT-DEP-ACCESS | Learning administrator and Category access | Yes | Every request | Verify | Delegate to the task-owned early preflight; functional grants and HCM person-data scope are distinct | resolve_category_preflight | Visible data does not prove related Category/Topic privileges, intended-role data access, or permission to mutate it | Obtain the required view/manage, related privilege, HCM data-role, and row access before approval | Privilege result, intended-role data-role result, access scope, and evidence timestamp |
| CAT-DEP-VALUES | Category subtype, Active status, and visibility values | Yes | Every create or update; subtype also applies to reads | Lookup | Current learningCommunities field LOV metadata | resolve_category_field_values | A shared endpoint and translated labels cannot establish portable system codes | Select exact current enabled values and retain their meanings | Category subtype code, Active code, visibility code/meaning, and effective evidence |
| CAT-DEP-IDENTITY | Existing Category and current state | Conditional | Retrieve, update, Topic, membership, branding, DFF, or readback operation | Lookup | Supplied learningCommunities ID/number finders and subtype-filtered word finder | resolve_category_identity | Existing operations need one accessible Category and fresh concurrency evidence | Supply ID/number or select one unique Category title result | Category ID, number, title, subtype, status, item link, last-modified evidence, current children, and fingerprint |
| CAT-DEP-TOPIC | Topic identity | Conditional | A Topic child row is requested | Lookup | learningCommunities ID/number finders or subtype-filtered word finder | resolve_category_topic | Category relationships may target one accessible Topic or Official Community and duplicates are parent-specific | Supply an exact Topic identifier or choose one match | Topic ID, number, title, subtype, status, accessibility, relationship state, and item link |
| CAT-DEP-TOPIC-ROUTE | Category-to-Topic write capability | Conditional | Add, update dates on, or remove a Topic association | Verify | Current returned communityLearningCatalogItems child metadata plus approved route registration | inspect_category_topic_capability | The generic Describe alone does not prove a registered Category-to-Topic executor or payload for every target | Resolve the exact child route, action, request fields, and registration; otherwise defer only that child row | Registered route, method, request fields, association key, action support, and verification timestamp |
| CAT-DEP-PERSON | Manager or person-member identity | Conditional | A person-based membership row is requested | Lookup | Target-visible Worker/person read contract | resolve_category_person | Names can be ambiguous and persisted membership requires a technical person identity | Supply a person number, work email, technical ID, or select one exact match | Person ID, person number, display name, work email, active evidence, and match count |
| CAT-DEP-MEMBERSHIP-ROUTE | Membership and group capability | Conditional | Manager/member, CSV, filtered-list, analysis, user-group, hierarchy-manager, directs, or criteria work is requested | Verify | Current userAccess and membershipCriteria metadata plus manual HCM Filtered Lists and group capability evidence | inspect_category_membership_capability | The supplied Describe does not prove every selection method, group action, or request representation | Use only methods whose exact target contract and privilege are confirmed; defer unsupported child rows | Supported method, child route, request fields, processing rule, withdrawal capability, privilege, and async contract |
| CAT-DEP-MANAGERS | Current and projected active manager set | Conditional | Any manager addition or removal, or stale-state check | Lookup | Current Category userAccess and membership readback | read_category_membership_state | Every persisted Category must retain at least one active manager | Add or retain an active manager before removing the current last manager | Active manager identities/count, member states, pending states, criteria state, and fingerprint |
| CAT-DEP-ASSET | Branding asset capability | Conditional | Branding is supplied or changed | Verify | Current assets child metadata and processing status | inspect_category_asset_capability | Asset limits and processing can vary by target and failure must remain separate from parent creation | Supply a conforming asset or omit/exclude only the asset operation | Route, supported type, MIME, size limit, request fields, processing status, and readback link |
| CAT-DEP-DFF | Target DFF metadata | Conditional | Every proposed create or update, even without supplied custom values | Lookup | Current learningItemDFF child and descriptive-flexfield metadata | resolve_category_dff_metadata | Contexts and segment names are environment-specific | Use only exact current Category-applicable contexts and segments | Context, segment name, data type, length, allowed values, and writable mapping |
| CAT-DEP-DATALOADER | Data Loader BC REST registration and operation | Yes | Any create or update mutation | Lookup | Current core.data-loader business-object registration, template, component, attribute, subtype-discriminator, and operation metadata | verify_category_dataloader_registration | Taxonomy mapping and REST availability do not prove a current loader registration, Category subtype mapping, or operation | Correct the learningCommunities registration or use only an explicitly documented Direct REST exception whose loader operation is proven unsupported | Registration discriminator, exact business object, Category subtype mapping, template, components, attributes, selected operation, and metadata fingerprint |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Every dependency applicable to the selected parent and child rows is exact and current | Read-only lookups may run; mutation still requires exact approval |
| Satisfied | An applicable profile option is already correctly populated and read evidence is current | Record it as satisfied and omit it from the user dialog |
| Decision Required | A triggered profile option needs the user's search preference or approval of an exact change | No mutation until the decision is included in the exact proposal |
| Child Row Blocked | A child reference, capability, or row-specific rule is unresolved | No for that child; independent valid parents and siblings may continue |
| Parent Row Blocked | Parent identity, title, access, subtype, manager safety, or approval is unresolved | No for that parent or any of its children |
| Operation Blocked | The requested operation is excluded or its registered contract is not confirmed | No for that operation |
| Not Required | A conditional dependency does not apply | No lookup needed |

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
| CAT.CHECK_DEPENDENCIES | decision | 2 | resolve_dependency | ready->CAT.RESOLVE_REFERENCE;not_required->CAT.RESOLVE_REFERENCE;blocked->CAT.HANDLE_ERROR | CAT.VALIDATE_INPUT | stop | Applicable profile, CAP, access, Category parent, and child dependencies are evaluated independently |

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
