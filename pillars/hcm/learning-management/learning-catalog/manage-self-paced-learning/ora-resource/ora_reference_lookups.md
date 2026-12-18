# Self-Paced Learning Reference Lookups

## Existing-item Evaluation addition

For the dedicated `existing_evaluation` request and standalone learnerFeedback
capture, use [existing-item Evaluation](../references/existing-item-evaluation.md).
Validate only one qualified learnerFeedback POST (empty collection) or PATCH
(single unconfigured ORA_NONE record) linked by the existing parent
number, with all unrelated sections empty. Parent-create defaults, main-content
creation rows and creation import keys do not apply. Require fresh same-user
access, complete protected-state/zero-usage and empty-feedback checks, current
registration/LOVs/questionnaire, exact captured rows, one Core approval, final
drift check and receipt-bound load/feedback/preservation readback. No direct REST,
write retry, automatic rollback, parent recreation or implicit indexing is selected.



## Deactivation reason

For immediate deactivation, follow [deactivation](../references/deactivation.md).
The declared owner follows the root Describe's learningItemInactiveReasonCode
LOV and its corresponding common lookup enabled/effective values. Require one
exact current reason, the same target, and current item CAN_DEACTIVATE. Present
current readable reason choices. Resolve `FND_TIMEZONE` through
`core.fusion-api.apps-common.profile-options` using
`self_paced_deactivation_intake.collect_preference`: validate the exact profile
definition, then GET `profileValues` with
`finder=ProfileOptionNameFinder;ProfileOptionName=FND_TIMEZONE`. Require a complete,
unique nonblank result. After a complete empty result only, read
`profileOptions/FND_TIMEZONE/child/userProfileOptionValues/{verified-principal}`
and require its returned `UserName` to match the Core-verified principal exactly.
No site-value, implicit UTC, failed-read or UI fallback is declared. Preserve the
current profile value and provenance in the bound observation; normalize explicit
`UTC` to `Etc/UTC`. Re-read before approval and rebuild on timezone drift.

## Standalone audience load

For a captured standalone `learningItemAudiences` section, follow
[catalog visibility and audiences](../references/catalog-visibility-and-audience.md).
Validate only the exact missing Person/User Group association rows with
`self_paced_audience_load.validate_capture`; do not require parent/content rows
or apply parent-creation defaults to this dependent load. Resolve current standalone
registration, Private receipt-bound parents, exact references and scoped access.
Active groups with ORA_NEEDS_PROCESSING produce a membership-readiness warning.
Absent manual audience audits and audience-only person-profile mappings use the
bounded Fusion-enforcement assessment; explicit denials or failed reads block.
Core owns the one retained approval and submission. No direct audience REST writes.
Other captures retain the parent/content rules below.


Current session behavior follows [current-execution.md](../references/current-execution.md):
accepted proposal conversion, exact Core capture, one final Core approval and
receipt-bound recovery. Archive-byte examples apply only to historical receipts.

All lookups are read-only. Resolve values in the execution target at request
time, keep evidence row-scoped, and redact opaque URLs and personal data from
routine artifacts.

Business workbook extensions follow [business-workbooks.md](../references/business-workbooks.md).
`self_paced_business_references` follows metadata-advertised common LOVs for
Publisher, Business driver, Learning level and Notification pattern and the
declared exact `publicWorkers` lookup for supplied author/instructor references.
These request-bound choices are collected by `catalog_foundations` after identity
verification. CAP replacement follows the separate source/destination contract in
[existing-item-updates.md](../references/existing-item-updates.md); current-item
scope never establishes destination access.

## Live Lookups

PDF opening choices use the declared reads under
[friendly intake](../references/friendly-intake.md#pdf-setup-and-opening-choices):
current `learningSelfPacedItems` Describe and the advertised display-mode LOV
plus its enabled/effective lookup codes. Do not enumerate learning items or
copy provider values. New PDFs omit storage/delivery providers under the bound
version-2 `fusion_default` policy. Validate current loader/REST omission support;
let Fusion select providers and independently verify their assignment with the
uploaded PDF after the approved load. This is not provider-inventory discovery
and does not certify unique default configuration.

Course relationship selectors accept number, exact title, or both through the
Course owner. Its current collection Describe and bounded exact-title query (or
complete literal-filtered collection for unexpressible titles), followed by an
independent number/item read, produce a separate resolved identity. See
[Course association handoff](../references/business-workbooks.md#course-association-handoff).
Neither discovery step grants mutation approval.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_self_paced_parent_type | Intake choices and every parent POST | Requested learning format name or code; exact target/row | self_paced_references.discover/enrich through Core REST: learningLookupsLOV findByLookupTypeAndContext for ORA_WLF_ELEARNING_TYPE and self-paced category; Apps Common lookupCodes for enabled/effective evidence | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive; category context and observation times | Require a unique current enabled/effective self-paced choice; preserve explicit choices; do not restrict ordinary links to Article | Resolved parent code and row-bound parent_type finding | Retain answers on unavailable, stale, incomplete, disabled or ambiguous choices; ask using readable current names |
| resolve_self_paced_text_fields | Create/update contains supplied or generated Objective or Ideal Learner | Normalized per-row inputs, operation, exact target and final artifact | Existing catalog_foundations.collect Describe and load_business_object_schema reads; self_paced_text_fields.assess; final catalog_preflight --stage final --artifact | Exact root REST attributes, type/writability/length, UCM root columns and registered DataType/DataLength/LookupName | Each field must agree across complete metadata; absence in all sources or confirmed non-writability is unsupported, contradictions/failed reads remain unverified | Exact root values, unsupported text omissions, capability/decision fingerprints and actual artifact proof | Block unknown capability; require exact-text omission acceptance for unsupported values and rerun final byte validation after changes |
| resolve_self_paced_preflight | Task, operation, target and required read-route context known during execution preparation; repeat final checks before loader approval only when evidence or scope changes | Active Run Book, signed-in principal, operation, selected rows, parent/child scope and final artifact | Catalog-local scripts/catalog_preflight.py --request with --execute-read --project-root for supported reads; references/preflight-contract.md; existing foundational routes only | Identity and exact roles/audit, CAP/object scope, loader permission, conditional profiles/references and deployed DFF metadata | Assess task-owned contracts; no GET, Describe, role name guess, caller verified flag or compiled registry proves write access | satisfied, missing, unverified, not_applicable, unsupported or loader-access or scoped audience assessed with source/time/scope/next action; assessed never verifies grants | Preserve proposals and independent rows; block exact execution approval for required unresolved checks |
| resolve_self_paced_loader_registration | Before any create or update mutation | Exact discriminator learningSelfPacedItems and selected operation | Through core.data-loader, inspect the paginated hcmRestApi resources latest dataLoaderBusinessObjects findDataLoaderBos result, exact business-object detail, template, components, and attributes | BusinessObjectId for internal follow-up only, BusObjTopDiscriminator, BusObjFileDiscriminator, ParentBusObjFileDiscriminator, template reference, component attributes, key metadata, and supported operation evidence | Require exactly one case-sensitive learningSelfPacedItems registration, a usable current template, a valid component hierarchy, and support for the selected operation; assess each selected scalar payload with scripts/catalog_component_contract.py using the full canonical Describe and core-resolved schema; resolve full component ancestry, exclude unverified Community content tabs, preserve Path section nesting and never drop unmapped requested fields | Exact discriminator, template and component contract, selected operation support, and metadata fingerprint | Stop mutation preparation on zero, multiple, malformed, incomplete, or operation-incompatible results; never substitute the raw learningSelfPacedItems REST collection |
| resolve_self_paced_identity | A create collision check or operation on an existing item is evaluated | Exact learningItemNumber when supplied; otherwise technical learningItemId; exact title for intake and advisory collision evidence | GET hcmRestApi/resources/{version}/learningSelfPacedItems?finder=findByLearningItemNumber;learningItemNumber={number}; or finder=findByLearningItemId;learningItemId={id}; use bounded q learningItemTitle exact equality for intake and collision evidence through self_paced_state.search, then resolve the chosen number or ID again; always follow returned item and child links | learningItemId, learningItemNumber, learningItemTitle, learningItemType, learningItemStatus, learningItemVisibility, learningItemDraftExists, learningItemPublishedExists, learningItemLastModifiedDate, publish and effective dates, catalog profile values, content state, metrics, whereUsed, changeRequests, userActionHints, and links | Require exactly one exact number or ID match for an existing item; zero exact-number matches permits create; title is never identity; normalize current evidence into a fingerprint | Exact identity, opaque returned item link, lifecycle, content and processing state, usage, metrics, action hints, change-request identifiers and status, and fingerprint | Stop an existing-item operation on zero or multiple exact matches; stop create on an exact-number duplicate; disclose exact-title collisions for resolution |
| resolve_self_paced_owner | A supplied owner must be validated | PersonNumber, Username, WorkEmail, or sufficiently exact DisplayName plus disambiguating evidence | GET hcmRestApi/resources/{version}/publicWorkers?finder=findByWorkerAttr with the applicable documented PersonNumber, DisplayName, WorkEmail, and OnlyPrimaryAssignmentFlag variables; for exact Username use its documented query; when authorized, use the read-only workers resource for an exact PersonNumber or PersonId query | PersonId, PersonNumber, DisplayName, Username, WorkEmail, effective and assignment evidence, links | Require one active accessible person matching the supplied exact identifier; never select the first fuzzy display-name result; require current target metadata to identify the exact writable owner field | Exact owner identifier accepted by the parent schema, sanitized match evidence, and lookup timestamp | Stop only the affected operation when owner is required; ask for a more exact identifier on ambiguity; never infer access authorization from identity alone |
| resolve_self_paced_language | Intake choices; language supplied or required | One or more language names or existing codes | self_paced_references.discover/enrich through Core REST: fscmRestApi/resources/{version}/naturalLanguagesLOV with EnabledLanguageFinder | LanguageCode, Name, EnabledFlag | Resolve each name/code uniquely from the complete enabled content-language list; installed interface languages do not apply | Readable intent, canonical comma-separated codes, target-bound selection evidence | Retain supplied names on missing, disabled, ambiguous or stale results; do not infer language from the UI locale |
| resolve_self_paced_lookup_value | A lookup-backed parent, content, or lifecycle field is supplied | Exact lookup type from current metadata; requested code or meaning; effective date when applicable | Follow the exact same-origin commonLookupsLOV route and LookupTypeFinder advertised by current Describe; current metadata uses /fscmRestApi/resources/{version}/commonLookupsLOV. When enabled/effective fields are omitted, use the Apps Common Lookups owner's exact commonLookups/{lookupType}/child/lookupCodes read | LookupType, LookupCode, Meaning, EnabledFlag or enabled status, start date, and end date | Require one exact currently enabled code or meaning and retain its exact lookup type; then apply the supported transition rule when lifecycle is involved | Lookup type, exact code, meaning, enabled and validity evidence, and transition evidence when applicable | Stop the affected row on missing, disabled, expired, future, or ambiguous values; never infer a code from a label |
| resolve_self_paced_catalog_profile | A profile is supplied, private publish needs one, or demo generation needs the target default | Exact profile number; otherwise exact name; or explicit request for the default seeded profile | GET hcmRestApi/resources/{version}/learningCatalogProfiles with its exact number finder; otherwise page and exact-match a supported name query | learningCatalogProfileId, learningCatalogProfileNumber, learningCatalogProfileName, status, visibility, isSystemDefault, processingStatus, last-modified evidence, audience-related child evidence, and links | Require one exact active usable profile; demo default requires exactly one current profile whose system-default flag is affirmative; private publish also requires compatible audience evidence | Exact profile number and ID, name, status, visibility, default flag, processing state, audience evidence, returned link, and lookup timestamp | Stop on zero, multiple, inactive, unusable, still-processing, or audience-incompatible results; never hard-code a target ID |
| resolve_self_paced_questionnaire | Content references a questionnaire | Subscriber, questionnaire code, version, and intended purpose | Use the task-owned questionnairesLOV Core GET route; exact name/code/version in WLF_ASSESSMENTS for Assessment or WLF_OBSERVATION_CHECKLIST for Observation Checklist, as declared by the respective questionnaire contract | Questionnaire ID, code, version, subscriber, purpose, status, effective dates, and links | Require one exact active version whose subscriber and purpose are compatible with Learning content | Exact questionnaire identity, version, status, subscriber, purpose, and lookup timestamp | Stop only the affected content row on missing, inactive, ambiguous, or incompatible results |
| resolve_self_paced_hcm_list | A filtered list is selected for validation | ListId when supplied; otherwise exact Name plus required Subscriber and ObjectName; expected ListScope | GET hcmRestApi/resources/{version}/hcmLists?finder=PrimaryKey;ListId={listId}; or finder=findByWord;Subscriber={subscriber},ObjectName={objectName},SearchTerms={name} | ListId, Name, Active, Subscriber, ObjectName, ListScope, LastUpdateDate, and links | Require exactly one result; exact Name when supplied; Active equals Y; Subscriber and ObjectName match runtime-approved Learning values; ListScope is compatible | ListId, Name, Subscriber, ObjectName, ListScope, active evidence, returned link, and lookup timestamp | Stop on zero, multiple, inactive, name, subscriber, object, or scope mismatch; do not infer association support |
| resolve_self_paced_dff | Every create/update, including when no DFF values were supplied | WLF_LEARNING_ITEM context and requested segment names and values | Follow the returned item's learningItemDFF child or use current target Describe and DFF metadata through the common DFF provider | Context code, segment identifier, data type, required and writable flags, value-set or validation rule, and current target timestamp | Require WLF_LEARNING_ITEM and one exact current writable definition for every supplied segment; validate each value against its target rule | Confirmed context, normalized exact segments and values, definition timestamp, and validation evidence | Stop on an unknown context, missing or duplicate segment, non-writable field, or invalid value; never copy target-specific segments between pods |
| resolve_self_paced_cap | A CAP reference, private access, default CAP, or unified listing prerequisite applies | Exact profile number or name; selected target; intended administrator | hcm.learning-management.learning-catalog.manage-catalog-administration-profiles read workflow via cap_workflow.execute; its shared REST preflight, exact lookup and profile inspection only | Profile number, name, description, status, visibility, system-default and processing status where supported; completeness and target evidence | Require one exact accessible profile from the same target with usable active/processing state; a default requires the verified system-default flag; incomplete pagination or missing status never proves readiness | Exact CAP identity, verified status/visibility/default facts, timestamp and read outcome; contributor authorization and learner audience remain separate evidence | Block the affected dependency on missing, ambiguous, incomplete, stale or unusable CAP evidence; delegate explicit CAP changes to the CAP owner without broadening its supported operations |
| read_self_paced_profile_options | During execution preparation with target/context resolved, before the final approval preview when a profile trigger in Design Rules applies; after each approved profile change | Exact triggered code from ORA_WLF_ENABLE_DL_API, ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD, ORA_WLF_SS_CATALOG_SEARCH_MODE, ORA_WLF_ALLOW_RETAKE_REDWOOD_PAGES_ENABLED, ORA_WLF_DISABLE_INCIDENT_REPORTING, ORA_WLF_ROLLUP_ON_COMPLETION, ORA_WLF_ELEARNING_AICC_ENABLE_EXTERNAL_PLAYER, ORA_WLF_ELEARNING_PLAYER_VERSION, ORA_WLF_HACP_ENABLE_429, ORA_WLF_HACP_SET_CORS_HEADER, ORA_WLF_JWPLAYER_VERSION, WLF_SCORM_AUTO_COMMIT, WLF_SCORM_COMMIT_INTERVAL_CNT, WLF_SCORM_COMMIT_INTERVAL_SEC, ORA_WLF_UPLOAD_PLAYER_LOGS; target, intended user and configured scope | Through core.fusion-api.apps-common.profile-options: GET /fscmRestApi/resources/{version}/profileValues; GET profileOptions/{ProfileOptionName} and its documented value child when configured scope or a change must be verified | ProfileOptionName, ProfileOptionValue, enabled/updatable level flags, configured scope and value, current-session effective value, returned links and timestamp | Require one complete exact-code result in the correct target and scope; absent or ambiguous required values block; never substitute a similar code. Effective current-session values alone do not prove Site configuration or another administrator access | Applicable code, scope, configured/effective values, satisfied/change-needed state, timestamp, and readback; source prerequisite evidence remains separately required | Block only the dependent operation on unreadable, missing, ambiguous, wrong-scope or stale evidence; do not default a missing value to Y |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Mutation route selection | Require the exact Data Loader registration and selected operation before artifact preparation; absence never authorizes Direct REST fallback |
| Parent write-contract evidence | resolve_self_paced_loader_registration must supply current root columns including effectiveOf for PATCH and supported actions; use the existing root Describe read for description type, operation writability and declared limits. Bind observations to environment, evidence reference, checkedAt and expiresAt; pass them with the exact final artifact to the Self-Paced write checker before approval, never as unauthenticated capability claims |
| Exact learning item number is known | Use findByLearningItemNumber and require exactly one returned item for an existing-item operation |
| Technical learning item ID is known | Use findByLearningItemId and require exactly one returned item |
| Item or child navigation | Follow the returned link; never manufacture the opaque item hash or child key |
| Create collision check | Exact number is authoritative duplicate evidence; exact title is advisory collision evidence only |
| Current-state fingerprint | Include normalized identity, last-modified value, lifecycle, visibility, profile, content, metrics, usage, action hints, and change-request state and observed ETags when present; HAR ETags do not prove If-Match or loader atomic-write protection |
| Owner lookup | Use Worker or PublicWorker only for read-only identity resolution; identity does not prove business authorization |
| Language label | Resolve readable names to enabled content-language codes at runtime and confirm serialization before the final approval preview |
| Objective or Ideal Learner | Use resolve_self_paced_text_fields: free-text fields have no lookup codes; current root REST, registered attribute and UCM template evidence determine persistence independently |
| HCM list association write | Stop as unsupported when the association is absent from the learningSelfPacedItems schema |
| Evidence changes after preview | Mark the row stale, invalidate approval, and rebuild the preview |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SPL.RESOLVE_REFERENCES | decision | 30 | reference_lookup | resolved->SPL.APPLY_DEFAULTS;not_applicable->SPL.APPLY_DEFAULTS;blocked->SPL.HANDLE_ERROR | SPL.CHECK_DEPENDENCIES | stop | Applicable exact identity, current state, or reference evidence is required |

## Title Search Policy

Title is accepted for intake and duplicate warnings, never as a write key.
Current Oracle collection documentation marks learningItemTitle queryable.
self_paced_state.search also requires queryable current target Describe,
exact equality, complete pagination (20 pages of 100, at most 60 seconds) and
unique returned numbers/IDs. Empty results are unavailable/inconclusive until
the same bounded read passes an independently resolved positive title control;
a known item missed by title is never absence evidence; multiple matches
require selection. Resolve the chosen number/ID again through the exact finder
and follow its returned self link. Query escaping for apostrophes, backslashes
and control characters is deliberately unqualified: use an exact number/ID for
those titles. Title collisions are advisory; SPL title uniqueness is not assumed.

## Snapshot and verification resolver

The resolve_self_paced_identity resolver is implemented by the parent Catalog's
self_paced_state reader. It uses existing FoundationReads and core clients,
retains complete relevant child pages, and binds the snapshot to target,
principal, operation, row, Run Book, timestamp and request fingerprint. See
[the executable evidence contract](../references/state-and-verification.md).
Parent identity, processing and content readiness remain distinct findings.

## Qualified specialist title discovery

Use the SPL-owned `self_paced_search` adapter only under
[search and read-back qualification](../references/search-and-readback-repair.md).
It declares the fixed read-only indexSearch POST and positive/negative controls;
Core owns transport. Exact title candidates are independently resolved by number/ID.
Public REST title filtering remains a separate diagnostic.

## Assessment questionnaire reference

For Observation Checklist content, use the same Core GET resource through
`self_paced_references.discover(project, context, kinds=('observation_checklists',))`
and the [checklist contract](../references/observation-checklist-questionnaires.md).
Require active `WLF_OBSERVATION_CHECKLIST` identity/version; never reuse Assessment
subscriber evidence. The chosen format remains explicit throughout preparation.

For read-only discovery before content selection, call
`self_paced_references.discover(project, context, kinds=('questionnaires',))`
under the normal intake identity/access checks. The task adapter lists all
bounded active `WLF_ASSESSMENTS` pages from the same `questionnairesLOV` resource,
displays Name/Code/Version/Scored, and binds explicit selection to context and
freshness. Incomplete lists cannot be used for selection or absence claims.

For new Assessment-backed SPL creation, use the task-owned Core GET route in
[Assessment questionnaires](../references/assessment-questionnaires.md), collected
inside `self_paced_content_contract.collect_observation` by `catalog_foundations`.
Resolve exact active `WLF_ASSESSMENTS` identity and version with complete pages;
do not substitute a generic questionnaire-reader assertion for execution evidence.

## Automatic generated-number controls

When no positive-control numbers are supplied or retained, use the bounded
collection GET discovery in [generated numbering](../references/generated-numbering.md#qualification-and-guarded-discovery).
Read only number, ID and title, at most 200 existing SPL records. Independently
verify the two selected controls and the positive/negative queries before the
proposed-title baseline. Discovery alone never proves absence or grants access.

## Evaluation questionnaire and availability lookups

For new Self-Paced Learning with Evaluation, use
[the Evaluation contract](../references/evaluation-questionnaires.md) and
`self_paced_evaluation`. Read active WFL questionnaires separately from main
content, retain all versions, and block an ambiguous active code.
Resolve feedbackType and feedbackCondition only through the learnerFeedback
Describe-advertised LOVs and enabled/effective Apps Common definitions. These
Core-backed reads do not authorize a feedback write.

## Cover-art and trailer asset qualification

For the named [asset-only route](../references/cover-art-and-trailers.md), use
`self_paced_media` and FoundationReads to resolve the exact existing item and
returned assets link, complete baseline, asset type/status LOVs and current
assets/assetBinaries Create-writable metadata. These checks are not parent
Data Loader registration, upload consent or permission to replace main content.

## Completion-policy observation for uploaded content

For SCORM/cmi5 file creation, the completion_policy foundation rule uses
`catalog_foundations.read_profile_observation` for `ORA_WLF_ROLLUP_ON_COMPLETION`.
Read the exact profile definition, effective-value list and complete
`profileOptions/{ProfileOptionName}/child/siteProfileOptionValues` collection.
A successful empty collection establishes no configured Site row; do not GET
the absent `/SITE` item or suppress HTTP errors. Preserve explicit Y/N and
confirmed unset values without assigning a default. This bounded exception to
the generic required-value rule applies only to upload creation and this timing
profile; failed reads, mismatched identities, ambiguity and unsupported values
remain blockers. See [completion policy](../references/cmi5-content.md#completion-policy-is-not-an-upload-prerequisite).
