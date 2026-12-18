# Official Communities Reference Lookups

All calls in this file are read-only. Never use a display label as a write
identifier, construct an opaque item hash, or borrow a resolver for an
undocumented membership, assignment, skill, qualification, or moderation
operation.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_official_community_preflight | Task, operation and target known; repeat final checks before loader approval only when evidence or scope changes | Active Run Book, signed-in principal, operation, selected rows, parent/child scope and final artifact | Catalog-local scripts/catalog_preflight.py --request with --execute-read --project-root for supported reads; references/preflight-contract.md; existing foundational routes only | Identity and exact roles/audit, CAP/object scope, loader permission, conditional profiles/references and deployed DFF metadata | Assess task-owned contracts; no GET, Describe, role name guess, caller verified flag or compiled registry proves write access | satisfied, missing, unverified, not_applicable, unsupported or loader-access-only assessed with source/time/scope/next action; assessed never verifies grants | Preserve proposals and independent rows; block exact execution approval for required unresolved checks |
| resolve_community_parent_create | Parent create for the selected task | Selected task, normalized retained business inputs and active project Run Book | pillars/hcm/learning-management/learning-catalog/scripts/community_create_resolver.py --request <request.json> --project-root <active-project> --execute-read; shared Fusion GET/auth, core.data-loader metadata and CAP read owner only | Live Describe, resource connection, enabled lookup values, template/component attributes, profile values, applicable CAP and attributed owner evidence | Exact selected subtype ORA_OFFICIAL_COMMUNITY; Active ORA_ACTIVE; Open ORA_PUBLIC; complete metadata and exactly one distinct learningCommunities registration; no self-service fallback | Resolved fields, provenance, per-check results, unresolved inputs, blockers and next permitted preparation step | Preserve supplied inputs; block only unresolved checks; never request lookup codes, upload, initiate or claim authorization |
| read_official_community_profile_options | Before proposal or execution and after an approved profile change | Exact applicable codes after trigger evaluation: ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD, ORA_WLF_COMMUNITIES_REDWOOD_ENABLED, ORA_WLF_CATG_TOP_REDWOOD_ENABLED for requested Redwood UI, and ORA_WLF_SS_CATALOG_SEARCH_MODE | Through core.fusion-api.apps-common.profile-options, read GET /fscmRestApi/resources/{version}/profileValues and select each exact applicable ProfileOptionName; only for a possible change also read GET /fscmRestApi/resources/{version}/profileOptions/{ProfileOptionName} and its applicable configured-value child, including siteProfileOptionValues/SITE for the unified-listing Site value | ProfileOptionName, ProfileOptionValue, SiteLevelEnabled, SiteLevelUpdatable, configured level key/value, and returned links | Evaluate the task behavior contract trigger first; require one unambiguous current effective result for each exposed applicable option and exact enabled/updatable configured-level evidence before proposing a change. Record already-correct options as satisfied and omit them from the dialog. Requested Redwood Official Community UI requires both discovered ORA_WLF_COMMUNITIES_REDWOOD_ENABLED and ORA_WLF_CATG_TOP_REDWOOD_ENABLED at configured/effective Y. An absent ORA_WLF_COMMUNITIES_REDWOOD_ENABLED is not assigned an inferred value; preserve absence and require evidence for the current supported control and community-management surface | Applicable option presence, effective value, configured level/value, enabled/updatable flags, satisfied or decision-required status, proposed old/new values, and post-change readback | Stop the dependent operation on ambiguous or unreadable applicable values, unsupported level/value, or readback mismatch. For unified listing, stop before a Site Y proposal until delegated CAP readiness and intended-administrator access evidence exist. For search tuning, preserve the current value unless an exact target-supported change is approved |
| resolve_official_community_identity | Create collision review, existing-item planning, child mutation, or reconciliation | Exact learningItemId or learningItemNumber; title and explicit selection only when no technical identifier is supplied | GET hcmRestApi/resources/{version}/learningCommunities using findByLearningItemId or findByLearningItemNumber; for title discovery use findByWord and require subtype filtering; follow the returned item link | learningItemId, learningItemNumber, learningItemTitle, learningItemType, learningItemSubType, learningItemStatus, learningItemVisibility, learningItemLastModifiedDate, featured dates, contribution setting, creator, and links | Require exactly one ID or number match; title discovery must yield one accessible Official Community after exact subtype filtering or an explicit user selection | Parent identity, subtype, state, returned item link, collision evidence, and normalized fingerprint | Stop on zero or multiple required matches, wrong subtype, inaccessible result, or incomplete returned link; do not treat a Category, Topic, or self-service result as the target |
| resolve_official_community_visibility | Create or visibility update | Exact requested visibility code or approved Open meaning | GET commonLookupsLOV on the live Describe resource connection (source FscmRestApi), finder LookupTypeFinder;LookupType=ORA_WLF_SS_CMNTY_VISIBILITY | LookupCode, Meaning, enabled status, validity, and lookup type | Require one exact current enabled value; an omitted value may use Open only when the target confirms its code and the proposal discloses it | Visibility code, meaning, enabled evidence, and default disclosure | Stop on missing, disabled, expired, ambiguous, or non-Open default evidence; never translate a meaning into a code by inference |
| read_official_community_state | Existing-item validation, impact preview, manager safety, pre-write stale check, or reconciliation | Returned item and applicable child links from resolve_official_community_identity | Follow the returned learningCommunities item link and only the child links required by the selected operation. For individual member/manager removal, read userAccess; read membershipCriteria or memberGroup only for operations that use those resources | Parent identity/state/last-modified values; active manager evidence when exposed; selected relationship keys, dates, states, metrics, usage, child links, and processing evidence | Require one complete current parent snapshot plus complete reads for each selected child and impact surface. For a HAR-matched individual userAccess withdrawal, criteria and memberGroup reads are not prerequisites; normalize only fields used by the proposal | Manager count, selected relationships, child state, last-modified evidence, impact summary, and normalized fingerprint | Stop the affected action on incomplete, inaccessible, ambiguous, or changed evidence; do not infer missing manager/member/assignment state from an unrelated child |
| resolve_official_community_loader_registration | Any create or update mutation is proposed | Exact business object learningCommunities, Official Community subtype, target environment, and selected create or update operation | Resolve current business-object registration and paginated template, component, attribute, subtype-discriminator, and supported-operation metadata through core.data-loader | Registration discriminator, exact business object, subtype mapping, template, components, writable attributes, supported operation, and metadata fingerprint | Require exactly one current learningCommunities registration whose template supports the Official Community subtype and selected operation; assess each selected scalar payload with scripts/catalog_component_contract.py using the full canonical Describe and core-resolved schema; resolve full component ancestry, exclude unverified Community content tabs, preserve Path section nesting and never drop unmapped requested fields | Registration discriminator, subtype mapping, template, components, writable attributes, operation, and fingerprint | Block the mutation on no or multiple registrations, missing subtype metadata, missing template metadata, or unsupported operation; Direct REST is allowed only for a separately named exception whose loader operation is proven unsupported |
| resolve_official_community_cap | A CAP reference, private access, default CAP, or unified listing prerequisite applies | Exact profile number or name; selected target; intended administrator | hcm.learning-management.learning-catalog.manage-catalog-administration-profiles read workflow via cap_workflow.execute; its shared REST preflight, exact lookup and profile inspection only | Profile number, name, description, status, visibility, system-default and processing status where supported; completeness and target evidence | Require one exact accessible profile from the same target with usable active/processing state; a default requires the verified system-default flag; incomplete pagination or missing status never proves readiness | Exact CAP identity, verified status/visibility/default facts, timestamp and read outcome; contributor authorization and learner audience remain separate evidence | Block the affected dependency on missing, ambiguous, incomplete, stale or unusable CAP evidence; delegate explicit CAP changes to the CAP owner without broadening its supported operations |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A parent collection returns an item | Verify the exact subtype and follow the returned item link; never construct an opaque item hash |
| A create or update mutation is requested | Run resolve_official_community_loader_registration before preview and execute the supported mutation through core.data-loader; do not substitute Direct REST automatically |
| A profile-option trigger does not apply | Do not query it as a decision dependency or display it in the user dialog |
| An applicable profile option is already correctly populated | Record it as a satisfied dependency and omit it from the user dialog |
| Unified listing or CAP-based administration applies | Require delegated applicable CAP readiness first; this skill delegates supported validation to the integrated CAP owner and never creates CAPs implicitly |
| ORA_WLF_COMMUNITIES_REDWOOD_ENABLED is present | Verify its current effective value and the community-management surface without hard-coding the required value |
| ORA_WLF_COMMUNITIES_REDWOOD_ENABLED is absent | Do not propose a value or manufacture a replacement; assess current UI surface only when requested, without blocking basic REST parent creation |
| Catalog search behavior is being designed or tuned | Ask for broader recall, balanced matching, or tighter precision only when a change decision is needed; preserve the current value otherwise |
| A profile-value change is proposed | Bind the exact option, level, old value, new value, and dependent effect to approval; after one approved write, reread configured and effective values before community work |
| A title search returns likely duplicates | Show exact accessible candidates and require user selection; a similar title alone does not block create |
| Open visibility is proposed | Require current enabled lookup evidence and disclose the default; otherwise ask for a supported explicit value |
| Current state is read | Fetch only children applicable to the request and fingerprint the exact fields and relationships used by the proposal |
| A required person, learning selector, membership, group, assignment, skill, qualification, or moderation resolver is absent | Stop only its dependent row and report the missing authoritative contract; never substitute another resource |
| Lookup or current-state evidence changes after preview | Invalidate the affected approval, skip the action, and rebuild its proposal |

## Local Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_community_group_evaluation | A User Group row is normalized | Supplied evaluation and withdrawal choice | Local scripts/community_intake_defaults.py: criteria; no Fusion request | Evaluation and withdrawal | Default omitted Required/Voluntary evaluation to Continuous and omitted Continuous withdrawal to Yes; preserve explicit choices and the separate Manager Once expansion | Normalized evaluation and disclosed default note | Reject an ambiguous or unsupported choice without changing it |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| OCM.RESOLVE_REFERENCE | decision | 3 | reference_lookup | resolved->OCM.APPLY_DEFAULTS;not_required->OCM.APPLY_DEFAULTS;blocked->OCM.HANDLE_ERROR | OCM.CHECK_DEPENDENCIES | stop | An applicable documented profile-option, identity, visibility, or current-state lookup is required |

## Shared create contract

For parent creation, use the shared executable contract: plain-text summary maps to learningItemDescription (source limit 4000, tighter live limits apply); never write communitySummary. Named IDs, numbers, effective dates and audit attributes are server-generated. Official contributions use Y/N; Topic enablement needs current capability evidence; Categories exclude contributions. A supplied CAP requires administration_context or association intent. Context does not write an association; unsupported requested association blocks full-request readiness. Needs Processing and UI profile absence alone are not REST parent blockers. Authorization delegates to the task-local early preflight: functional access and object scope remain required; loader access alone may be assessed under the documented compatibility policy, with unverified grants disclosed and all other approval gates retained. CAP runtime policy is unchanged. Deployed DFF requirements and complete intended payload are checked before preparation. Creator-manager assignment is attempted after commit and requires separate readback.

See [shared evidence and executable interface](../../references/community-create-contract.md).

## Design evidence for unresolved child mappings

Consult [the design-to-adapter backlog](../../references/community-end-to-end-readiness.md#design-to-adapter-mapping-backlog)
when resolving membership, relationships or other child capabilities. SDD paths,
field names and sample methods contain inconsistencies. Resolve full current
ancestry and returned links through the existing declared route; a source example
does not create a Direct REST exception or authorize indexSearch POST.

## Steps 1–3 executable lookup adapters

`official_community_operations.find` implements `resolve_official_community_identity`:
shared GET on learningCommunities with an exact subtype plus ID/number/title
query, complete shared pagination, response identity checks and returned item
link. `managers` implements the parent workflow's manager portion of
`read_official_community_state`, following that item's exact userAccess child.
Returned links must remain on the configured origin and exact parent ancestry.
No arbitrary endpoint input or constructed opaque key is accepted.

`LiveProvider.session_person` correlates the verified principal through an exact
SCIM username read to worker personNumber, then an exact workers lookup to personId.
This is creator-manager verification identity, not a general people search or
permission grant. Existing core REST transport and active project binding own
all these reads. Other child lookups remain outside this delivery.

`resolve_row` reuses existing create resolution and performs separate update
Describe/registration/field checks. The [parent workflow](../references/parent-workflow.md)
defines the bound loader date-effectivity evidence; no missing mapping permits
an automatic Direct REST fallback.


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

For generated mode, inspect both current user-key mappings, field lengths, templates and REST Describe through the declared provider. Do not perform a proposed-number collision lookup when no number was supplied. Use exact-title/subtype discovery only with the approved baseline and exact identity/state readback; it does not prove creation provenance. A Course parent field does not identify a unique Community.

Supported individual member and manager operations use the dedicated session evaluator in `community_membership_live.py`, following [Community membership workflow](../../references/community-membership-workflow.md). Each operation remains limited to its own source evidence, role safeguards and Data Loader mapping; association rule results cannot substitute for membership validation.

Apply the shared [association target contract](../../references/association-workflow.md#target-format-and-hierarchy-contract) for owner/catalog format mapping, subtype compatibility, qualified title discovery and retained child-content checks. New Self-paced Learning and Category-to-Official requests use disclosed parent-first staging. Unqualified title search requires exact number/ID selection.
