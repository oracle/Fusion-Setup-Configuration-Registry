# Assignment reference lookups

For `update`, select [Data Loader profile edits](../references/data-loader-edit.md); for `cancel`, select [Data Loader profile cancellation](../references/data-loader-cancel.md). Both use the task-local `profile_edit_loader.evaluate` branch before the creation checks below. It evaluates current operation-specific lifecycle rules and exact Core-captured rows without calling or waiving the sibling create-only scope guard. Explicitly requested direct REST lifecycle operations retain their separate declared route and approval. Creation and other selected legacy operations retain their existing rules.

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

For lifecycle profile resolution, apply the
[collection-row identity rules](ora_lifecycle_execution.md#collection-rows-and-profile-identity),
including explicit effectiveDate on every profile/child page, Framework 9 links
and a stable dated item read bracketing complete children. Collection settings
are historical discovery observations, not the current item baseline. A response row count
is not a count of distinct profiles. For cancellation intake, select
`LifecycleClient.cancellation_options` after task/access/profile checks and before
asking for a reason. It follows the current Describe-advertised reason LOV,
retains meanings and fully pages both the LOV and its exact Common Lookup setup
records. The [reason setup qualification](ora_lifecycle_execution.md#cancellation-reason-setup-qualification)
selects the Core Common Lookup collection finder, returned owner self link and
returned lookupCodes child link. Require matching codes, explicit enabled state
and valid dates; exclude disabled/ineffective choices and block incomplete or
conflicting evidence before displaying a menu. No alternate lookup view or
lookup write is selected. The
[guided interaction](ora_lifecycle_execution.md#guided-interaction) presents these
options and binds an explicit selection before session preparation. Existing
create and processing routes retain their own contracts.

## Live Lookups

For FILE creation use current Core metadata and the [text-staging contract](../../references/person-file-source-contract.md#collision-protection-and-evidence-reuse).
Require text LOCAL/PARENT mappings and nonnumeric import tokens before source
preparation and again on actual Core capture. Publicly omitted payload flags,
historical success and deployment confirmations are not ordinary create gates.
Exposed contradictions or invalid optional supplied mapping rows still block.
All profile creation stays with Core Data Loader and its single approval.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_assignment_loader_schema | Before any load or metadata sample | Selected environment and exact discriminator learningAssignmentProfiles | Core Data Loader schema workflow: dataLoaderBusinessObjects discovery, advertised findBusinessObjectsForFSCR and returned component/attribute/UCM links; GET only | Exact discriminator, ObjectType, full ancestry, keys, writable fields, actions and template | Require one exact match, complete pagination and matching task/environment; failed live metadata is not replaced by the APEX page | Current loader schema and operation mapping; for manager-hierarchy creation verify root/criterion parent import-key linkage and omit the optional generated criterion ID; no approval | Block ambiguous, denied, mismatched or incomplete metadata; correct the exact contract and rerun preflight |
| resolve_assignment_learning_item | Supported catalog create after local scope check | Selected course, learning_path, self_paced or event family; literal learningItemNumber/ID and target/principal | Reuse catalog owner read-only identity readers through Core REST: manage-courses resolve_course_identity, manage-learning-paths resolve_learning_path_identity (GET learningPaths exact advertised number/ID finder), or manage-self-paced-learning resolve_self_paced_identity (GET learningSelfPacedItems exact advertised number/ID finder), or manage-events resolve_event_identity (GET learningEvents with findByLearningItemNumber or PrimaryKey and returned same-origin item link); for Event title-only input the assignment-owned ../../scripts/event_title_lookup.py resolve_event_title selects current Events Describe, exact-title GET with complete pagination, optional candidate selection, then PrimaryKey and returned-item verification under ../../references/event-title-lookup.md; see ../../references/administrator-create-contract.md for owner links; follow returned same-origin item link | Exact learningItemId, learningItemNumber, learningItemType, publication, effective dates, status, specialist access and current target metadata | Exactly one literal identity match and current eligible owner state; validate_catalog_item with the selected family against captured profile fields. A title/index hit alone is insufficient. Profile types are ORA_COURSE, ORA_SPECIALIZATION or ORA_ELEARNING; public SPL parent format types and Event delivery subtypes are distinct. Apply ../../references/event-create-contract.md: Event maps to ORA_ELEARNING, Once only, specific Required due date, no Event renewal/capacity override; do not treat an SPL Learning Event format as a scheduled Event. Omit derived/read-only learningItemType and let the service resolve by ID/number | Independent in-memory catalog identity, eligible state and profile family; no catalog mutation | Block ambiguous, inaccessible, unpublished, ineffective or mismatched item identity; never substitute a course, copy an index type, publish an item or widen access |
| resolve_assignment_learning_defaults | Supported create after independent eligible learning identity and Assignment Type selection, and again before proposal selection | Original explicit inputs, selected family/type, current target/principal and eligible owner ID/number | Core REST GET learningCatalogItemDetails/describe, then ../../scripts/profile_preparation.py review_with_item_defaults using ../../scripts/profile_item_defaults.py read_defaults at /hcmRestApi/resources/11.13.18.05/learningCatalogItemDetails/{learningItemId}; Framework 9, onlyData and explicit fields, one 15-second bounded GET; follow ../../references/profile-item-defaults.md | ID, number, type, validityPeriodBeginRule and validityPeriodExpiry fields; non-Event isRenewalsEnabled and renewal period/option/due/reassign fields listed in the reader | Require current advertised fields/item GET and exact owner ID/number with family-compatible type. Bind observation to target/principal/item/type, at most five minutes. Null is absence; omitted attributes or failed reads block. Re-read before selection; changed settings require a revised proposal | Private learning-default observation and effective settings with origins; user values win; structured configuration validation, capture and saved-settings checks remain mandatory; Events/Voluntary never inherit renewals | Block missing, denied, malformed, changed or stale evidence. No fallback after failed reads, tenant-rule inference, catalog mutation or approval bypass |
| resolve_assignment_due_lookups | Required create or any supplied initial/ongoing due rule | Captured date mode/unit codes and current profile Describe | GET learningAssignmentProfiles/describe through Core REST; use advertised unit LOV links for assignmentDueInUnits and ongoingDueInUnits. For writable assignmentDueDateType and ongoingDueDateType without LOV annotations, use ../../scripts/profile_choices.py with the exact source-qualified types ORA_WLF_ASSGN_DUE_DATE_RULE and ORA_WLF_ASSGN_DN_DUE_DATE_RULE through the current renewalPeriodVA-advertised commonLookups owner endpoint below; complete bounded pagination | Literal mode/unit codes, meanings and available enabled/effective fields | Each supplied code must have one current exact applicable match; required initial and required Continuous subsequent-run groups must be complete; preserve user choices | Verified initial/subsequent due rules; no guessed defaults or obsolete design-sample aliases | Block absent, partial, denied or unsupported metadata/lookup results; correct before preview |
| resolve_assignment_profile | Before create duplicate checks, update, cancellation, processing or readback | Exact assignmentProfileNumber and effective-date context | GET /hcmRestApi/resources/11.13.18.05/learningAssignmentProfiles with q=assignmentProfileNumber='<escaped exact value>'; then returned same-origin item link; verify current Describe marks the field queryable | assignmentProfileId, assignmentProfileNumber, assignmentProfileStatus, processingRule, requested fields and child links | Fully page results and require literal number equality; zero for a new supplied number; exactly one identity for non-create. Current-state contract only; separately qualify other effective contexts. The number finder also resolves profiles using assignmentProfileNumber without an internal SysEffectiveDate binding; title is not update identity | Current immutable baseline, item/action/criteria/record links | Block duplicate creates, zero or many update matches, opaque-key guessing and stale state |
| resolve_assignment_worker_list_access | Existing Worker assignment filtered list selected; at LAP.RESOLVE_REFERENCES after normal task/identity/scope checks and before list resolution | Current target and verified same-session OAuth principal, Evaluate As, item, aware observation time; optional current attributable HCM-security audit | ../../scripts/worker_filtered_lists.py observe_selection_access; Core REST exact-user GET /hcmRestApi/scim/Users with JSON-quoted userName filter and count 2; or consume the current owner audit under ../../references/worker-filtered-list-contract.md; no Learning UI navigation | Exact active user, complete literal role codes; or target/user/context/time-bound audit with exact Worker action view and WLF_SELECT_LEARNING_AUDIENCE_BY_FILTERED_LIST_PRIV | Require reviewed Learning Specialist/duty grant chain or exact attributable allow; a supplied deny or invalid audit never falls back. Do not infer from generic integration roles or successful profile/list GET. Freshness at most five minutes | Private backend selection-access observation, assessment basis, verified-grant/deployment limits and warnings; no role grant or mutation | Unknown/custom roles need current owner-audit evidence. Wrong identity, stale/incomplete/denied/failed evidence blocks; no browser or broader-principal fallback. Preserve source-mapped assessment warning in Core preview and final outcome |
| resolve_assignment_filtered_list | Existing Worker assignment filtered list selected, after backend selection-access preflight and normal task checks under worker-filtered-list-contract.md | Exact list name or native decimal ListId, optional explicit candidate selection, current target/principal/Evaluate As/item and retained access observation | ../../scripts/worker_filtered_lists.py resolve through Core REST GET at target-observed hcmLists collection with findByWord;Subscriber=LEARNING,ObjectName=WORKER_ASSIGNMENT_EXTRACT, complete bounded pagination, then independent GET of the selected ListId item | ListId, Name, Active, ObjectName, Subscriber, ListScope and definition/version fields when advertised | Require current Describe collection/item GET and finder; exact unique name/number match, Active Y and Worker object/Learning subscriber; fresh input/target/security-bound access evidence. List GET alone does not prove audience-selection permission | Retained private list observation; native ORA_WORKER_ASGN_FLTRD_LST and assignmentProfileCriteriaTypeId=ListId through the native builder, never a roster or invented business-number attribute | Preserve ambiguity for candidate selection; missing dependency routes to HCM Filtered Lists without authoring. Denied, inactive, mismatched, stale, incomplete or timed-out reads block without another endpoint or broader principal |
| resolve_assignment_learning_list_access | Existing Learning assignment filtered list selected; at LAP.RESOLVE_REFERENCES after normal task/identity/scope checks and before list resolution | Current target and verified same-session OAuth principal, Evaluate As, item, aware observation time; optional current attributable HCM-security audit | ../../scripts/worker_filtered_lists.py observe_selection_access with criteria_type=LEARNING_TYPE; Core REST exact-user GET /hcmRestApi/scim/Users with JSON-quoted userName filter and count 2; or consume the current owner audit under ../../references/learning-filtered-list-contract.md; no Learning UI navigation | Exact active user, complete literal role codes; or target/user/context/time-bound audit with exact Learning action view and WLF_SELECT_LEARNING_AUDIENCE_BY_FILTERED_LIST_PRIV | Require reviewed Learning Specialist/duty grant chain or exact attributable allow; a supplied deny or invalid audit never falls back. Do not infer from generic integration roles or successful profile/list GET. Freshness at most five minutes | Private backend selection-access observation, assessment basis, verified-grant/deployment limits and warnings; no role grant or mutation | Unknown/custom roles need current owner-audit evidence. Wrong identity, stale/incomplete/denied/failed evidence blocks; no browser or broader-principal fallback. Preserve source-mapped assessment warning in Core preview and final outcome |
| resolve_assignment_learning_filtered_list | Existing Learning assignment filtered list selected, after backend selection-access preflight and normal task checks under learning-filtered-list-contract.md | Exact list name or native decimal ListId, optional explicit candidate selection, current target/principal/Evaluate As/item and retained access observation | ../../scripts/worker_filtered_lists.py resolve with criteria_type=LEARNING_TYPE through Core REST GET at target-observed hcmLists collection with findByWord;Subscriber=LEARNING_AUDIENCE,ObjectName=LEARNING_RECORDS, complete bounded pagination, then independent GET of the selected ListId item | ListId, Name, Active, ObjectName, Subscriber, ListScope and definition/version fields when advertised | Require current Describe collection/item GET and finder; exact unique name/number match, Active Y and Learning Records object/Learning Audience subscriber; fresh input/target/security-bound access evidence. List GET alone does not prove audience-selection permission | Retained private list observation; native ORA_LEARNER_ASGN_FLTRD_LST and assignmentProfileCriteriaTypeId=ListId through the native builder, never a roster or invented business-number attribute | Preserve ambiguity for candidate selection; missing dependency routes to HCM Filtered Lists without authoring. Denied, inactive, mismatched, stale, incomplete or timed-out reads block without another endpoint or broader principal |
| resolve_assignment_evaluate_as | Continuous administrator create, before audience resolution and again on evaluator change; normal ready-task, target, verified principal and reference-read checks apply | Explicit name, person number, work email or PersonId, or omitted current-user default; optional explicit name candidate selection | ../../scripts/profile_evaluate_as.py resolve through Core REST JSON POST /hcmRestApi/redwood/11.13.18.05/workerSearchesV2 under ../../references/profile-evaluate-as.md; always PersonSearch/EvaluateAsSearch securityFilters and source-qualified assignment filters. Current user and number/email identity discovery reuse Learning Audience person_lookup owner callbacks | Minimal PersonId, DisplayName, PersonNumber; strict complete bounded paging and independent repeated scoped PersonId reads | Resolve one exact name or require explicit current candidate selection. Every identity including self must pass Choose Run As scoped checks. V2 Describe is a placeholder, not a required metadata gate. No legacy workerSearches fallback. Require fresh target/principal/item binding and current writable Profiles loader schema | Canonical runAsPersonId, origin and private observation/preparation. Obtain all audience evidence under returned effective evaluate_as context before proposal; OAuth principal remains unchanged | Denied, missing, changed, malformed, stale or incomplete evidence blocks; empty is inconclusive. Never infer eligibility from identity lookup, switch credentials or relabel old audience evidence |
| resolve_assignment_person | Individuals, hierarchy roots or person-file entries are selected, alone or in mixed profiles | Explicit identifier kind, exact person number, work email, full/partial name or independently supplied person ID and selected target/principal | Reuse Learning Audience scripts/person_lookup.py and ora_reference_lookups.md resolve_criteria_person_by_name_or_number / validate_criteria_person_id through Core REST workersLov; findByWord with WlfLearningAssigneeByAdmin and the owner finder arguments | PersonId, PersonNumber and minimal permitted identity context; complete bounded pagination and fresh same-scope ID validation | One exact literal number/email/full-name match or explicitly selected candidate ID in the Learning assignee scope; names and work email use the existing owner finder and literal matching, partial names always require selection; retain owner finder parameters and no alternate person-service fallback; resolve every captured file entry without dropping failures | Current resolved person ID/number and scoped evidence; names/emails/IDs become independently resolved numbers inside the reviewed attachment, preserving its audience method; no grant changes | Block absent, ambiguous, malformed, denied or incomplete references; never choose a similar display name, reinterpret IDs as numbers or broaden scope |
| resolve_assignment_user_group | An existing User Group is selected alone or mixed | Exact group name or number; optional explicit name/number kind and selected candidate number; current group Describe and bound target/principal/Evaluate As/item context | At this reference step use ../../scripts/user_groups.py resolve through Core REST GET /hcmRestApi/resources/11.13.18.05/learningOrganizations. Require metadata-advertised queryable selectors; exact escaped q equality discovery and independent numeric-ID query, then item GET using returned @context.key encoded once. Fully page returned same-origin participantPersonList; private groups also require the authenticated principal in current active/nonremoved managerPersonList. Follow ../../references/user-group-contract.md | Group ID, number, title, status, processingStatus, visibilityAdministrator, available participantsCount, opaque key, complete current active members and counts, current processed-manager rights, observation time and bound integrity digest | Exactly one accessible Active, successfully processed group; empty groups do not establish a nonempty overall audience. Show title/number/available participant count; duplicates require selection. Recheck group identity/state after membership pagination; reference freshness and membership must match before capture | Current private group observation for CapturedMixedAudience, proposal summaries and complete learner readback. Retain native ORA_LEARNING_ORGANIZATION ID/number for Once/Continuous; never flatten to people or FILE | No match returns missing dependency CUSTOM_MANAGE_USER_GROUPS to Learning Audience / Manage User Groups, never group creation. Block an empty overall audience and denied, inactive, unsettled, malformed, stale, changed or incomplete evidence; no broader scope or search POST fallback |
| resolve_assignment_processing_mapping | Qualified administrator create after validate_execution_scope passes; other scenarios stop locally | Source external processing code and current Core metadata / Describe attributes | Core GET learningAssignmentProfiles/describe; follow its item.links advertised processingRuleVA LOV through Core REST, with complete bounded pagination; use the current registered schema from resolve_assignment_loader_schema | Queryable assignmentProfileNumber; processingRule attributes; complete ORA_WLF_ASSGN_PROCESS_RULE LookupType/LookupCode rows; exact source sections and LOCAL/PARENT keys | validate_profile_describe checks profile identity and complete unique external Once/Continuous codes without inspecting the separately selected Process action; validate_process_action_describe belongs only to qualified explicit processing. It confirms the codes despite internal one-character metadata; preserve the external code unchanged. Normal release includes required/voluntary, Once/Continuous, course/path/self-paced creation for the released audience shapes in ../../references/administrator-create-contract.md; source-backed support is distinct from historical live acceptance | Current enum, native serialization and linkage for the selected qualified create; other actor/lifecycle/audience combinations return CREATE_SCOPE_QUALIFICATION_REQUIRED or LIFECYCLE_QUALIFICATION_REQUIRED | Block schema/code disagreement or unqualified scope. No Y/N translation, guessed IDs or implicit exception |
| resolve_assignment_assign_as | Administrator create or an assignAs change | Effective user/default assignAs with origin and current profiles Describe | GET the same-target commonLookupsLOV URL advertised by assignAsLOVVA in learningAssignmentProfiles/describe through Core REST; current finder is LookupTypeFinder with LookupType=ORA_WLF_ASSIGN_ATTR_LOOKUP | LookupType, LookupCode, Meaning and available eligibility fields; complete pagination | Require a complete response and exactly one literal selected code under the advertised lookup type; describe optionality does not remove the administrator-create requirement | Validated selected assignAs; preserve subtype and attribution identity | Block absent, ambiguous, partial or denied results. Use a current effective product default when omitted and disclose its origin; ask only when no valid value can be established. Never invent or substitute an alias |
| resolve_assignment_person_list | A person-list attachment is selected as ORA_DEST_PERSON_FILE | Captured original bytes; explicit person_id or person_number semantics; current target/principal and schema; retained private preparation | Local ../../scripts/person_list_attachment.py: prepare_person_attachment with the declared Learning Audience person reader before Core capture; validate_captured_attachment on exact Core session rows; registered Data Loader root -> learningAssignmentProfileCriteria -> personAttachment only | Every source position, current PersonId/PersonNumber, DatatypeCode, FileName, FileContents, exact native criterion parent/key mapping and tenant file policy; private expected learner set | Resolve every entry exactly; one unquoted ASCII person number per line; base64 once; one FILE child per selected criterion; validate captured bytes against reviewed preparation; Core owns current native linkage and approval | Attachment fields and expected learner set in memory, redacted counts for preview; complete record reconciliation after load, using ../../references/person-file-source-contract.md | Block the specific PERSON_LIST input/capture finding or LAP-PERSON-LIST-LINKAGE when current native keys cannot bind the create; preserve all errors and the requested file audience, including each file within a mixed profile; no direct POST or individual-row substitute |
| resolve_assignment_inline_list | Inline ORA_DEST_PERSON_NUMBERS or ORA_PERSON_EMAIL_LIST is selected | Captured requested method | Local assignment_policy.validate_execution_scope and validate_audience only; no external inline-list reader is selected | Requested criteria type and operation | Always return PERSON_LIST_INLINE_ROUTE_PENDING for these unqualified methods; preserve all requested rows | Explicit blocking finding; no mapped values or payload | Stop this selected request. Track missing serialization/receipt qualification in capability-matrix.md; do not substitute a FILE or individual audience |
| resolve_assignment_configuration_choices | Continuous frequency or renewal/validity/prior preparation after ready-task, identity and read-access checks | Selected configuration, current target/principal/product date and actual Profiles Describe | Core REST GET current Profiles Describe and exact same-origin commonLookupsLOV links/finder through ../../scripts/profile_choices.py; follow Current renewal and frequency choice inspection below | Current writable attributes, exact LookupType/LookupCode/Meaning/eligibility and complete bounded observations with aware times | Require exact current schema/code applicability and fresh scoped observations; source-qualified no-LOV types use only the allowlisted types and the renewalPeriodVA-advertised endpoint below | Private choice observations for prepare_configuration or profile_processing.prepare_frequency; choices alone are not effective defaults or load approval | Stop denied, absent, changed, partial, stale or ambiguous evidence; no alternate endpoint, guessed mapping or source-snapshot substitution |
| resolve_created_assignment_profile_number | Before submission when Fusion will generate an unknown number, then after terminal successful load | Original capture, independently resolved item, current Describe, same target/principal and successful Core receipt for post-load correlation | Core REST GET the Profiles collection with q=learningItemId=<exact verified ID>, pinned effectiveDate and complete pagination; Describe must mark learningItemId queryable | Private pre-load logical identity baseline, then one attributable new identity, number, item, title, creator and creation timestamp | Apply the generated-number identity contract in ../../references/profile-contract.md; then resolve_assignment_profile by the discovered exact number and follow its canonical item link | Independently resolved generated number and complete item baseline; no profile ID required in the loader receipt | Preserve unverified result on incomplete, missing, pre-existing, conflicting or ambiguous identities; no title-only match, write or replay |
| resolve_assignment_configuration_readback | Terminal successful configured profile load | Original private capture expectation, successful Core receipt, independently resolved supplied/generated number and same target/principal | Core REST GET exact-number lookup and returned same-origin profile item; follow Saved configuration result read below | Exact profile/item/type identity and every active/inactive controlled root field | reconcile_configuration requires complete saved settings and independently resolved identity; pass resolved_profile_number for generated numbers and validate any supplied receipt profile ID | VERIFIED_CONFIGURATION or errors/UNVERIFIED only; no assignment/future-renewal/ingestion claim | Preserve unverified outcome on denied, incomplete or mismatched data; no write, opaque-key guessing or processing retry |
| resolve_assignment_analysis_report | Existing ORA_DEST_ANALYSIS selected; bounded candidate browsing after active Run Book, ready-task, target, verified identity and reference-read access; exact resolution at LAP.RESOLVE_REFERENCES after completed scope checks | For candidate browsing use analysis_reports.browse with blank/user search text and private folder/seen-name/offset continuation; learning identity is not required for browsing. For resolution require exact case/space-preserved report name or full catalog path; optional identifier_kind Report name or Report path, blank infers a path from leading slash; current HTTPS origin, environment, principal, Evaluate As and item; verified same-session OAuth subject | ../../scripts/analysis_reports.py resolve through Core standard Fusion REST POST /hcmRestApi/redwood/11.13.18.05/analysisReportList with JSON offset, limit 25 and searchTerm; read-only catalog query under ../../references/analysis-report-qualification.md, not report execution; Framework 9, configured-origin pinning, bounded timeout and no helper retries | analysisReportPath from configured WLF_RBA_BI_FOLDER; analysisReports with analysisReportName, owner and lastModifiedDate | Parse the business reference locally; search only its exact final name. A supplied parent path must exactly match the service-returned analysisReportPath on every response; no other folder or recursive subfolder search. Positive literal direct-child name, independent repeat with unchanged folder/name/metadata; advance offset by actual count including limit+1; default 40-page per-pass cap and shared 60-second deadline. Empty responses can conceal BI failures and never prove absence. No catalog-enumeration or learner-count claim | Private current identity observation; native ORA_DEST_ANALYSIS and reportName through CapturedMixedAudience, without supplied destination or generated criterion IDs. Fresh unchanged references required for review, strict evaluation and readback | Block absent, denied, changed, malformed, stale or budget-exhausted references. Resolve report access/setup with its owner; no report creation, folder change, direct BI executor, alternative endpoint or broader principal. Strict advance population requires a separate secured provider; never downgrade failed preview |

## Current renewal and frequency choice inspection

After current target/principal/read-access and ready task checks, metadata-only
qualification may select `resolve_assignment_configuration_choices` for
renewalPeriod, renewalOption, processingFrequency and initial/ongoing due units.
Use ../../scripts/profile_choices.py with the actual current Profiles Describe.
It binds the exact advertised childRef/LookupCode map and same-origin
commonLookupsLOV link/finder before the callback uses the existing Core REST client,
Framework 9, full bounded pagination and current product date. No guessed URL,
alternate provider, lookup mutation or automatic retry is selected. Return current
codes/meanings and whether eligibility fields are exposed. This inspects available
choices, not effective UI/item/tenant defaults or a verified three-rule native
mapping. Do not release advanced execution from choice discovery alone.

For renewal/validity preparation, the same metadata-only step may also read the
advertised retakeInUnitOfMeasure and existingCompletionValidityRule LOVs.
Source-qualified fields without an attribute LOV are assignmentDueDateType
(ORA_WLF_ASSGN_DUE_DATE_RULE), ongoingDueDateType
(ORA_WLF_ASSGN_DN_DUE_DATE_RULE), retakeRule
(ORA_WLF_ASSGN_CONFLICT_RULES), validityPeriodBeginRule and
validityPeriodExpiryFrom (ORA_WLF_ASSGN_VALIDITY_RULE), validityPeriodExpiryRule
(ORA_WLF_ASSGN_VALID_EXP_RULE), and validityPeriodExpiryMonth
(ORA_WLF_ASSGN_RULE_MONTH). These exact types are established by the inspected
Profiles layout in ../../references/profile-source-contract.md. Require the
current writable root attribute and reuse the exact current same-origin
commonLookupsLOV endpoint/finder contract validated from renewalPeriodVA;
change only its allowlisted LookupType through profile_choices.py. Fully page
through Core REST GET, preserve target/principal/product-date scope, and stop
on denied, missing or changed contracts. An absent attribute LOV is not permission
to try another service. These reads establish current code/meaning sets, not UI
effective defaults or permission to load.

## Processing Frequency preparation and saved-value read

For every Continuous create, select the existing configuration-choice read for
processingFrequency after normal scope/target/read-access checks. Follow
../../references/profile-processing-frequency.md and ../../scripts/profile_processing.py.
Resolve the explicit native code or displayed meaning, or the source-backed
Default only if current writable schema and choices admit it. Keep its origin
and private frequency_preparation. Before preview, bind and compare the complete
selected batch with Core's actual captured records using bind_frequency_population
and validate_frequency_capture; frequency and processingRule must match and
evidence must be no more than five minutes old. Apply the separate Evaluate As
selection and capture checks in ../../references/profile-evaluate-as.md.

After terminal load success, the same independently resolved profile-item Core
GET used below may select frequency readback. Require current readable attributes;
request processingFrequency, processingRule, assignmentProfileId,
assignmentProfileNumber, learningItemId and assignmentType. Pass the retained
capture expectation, complete saved item and independently resolved identity to
reconcile_frequency, including resolved_profile_number for a generated number.
Retain the successful load receipt separately. VERIFIED_FREQUENCY proves only saved frequency/mode;
unknown/mismatched/incomplete results remain UNVERIFIED/nonzero. Do not launch
an extra scheduler, guess a next run time or replay creation to repair a mismatch.

## Evaluate As preparation and saved-value read

For every Continuous create, resolve the evaluator before audience evidence as
specified in ../../references/profile-evaluate-as.md. Pass the current observation
to profile_preparation.review_for_proposal, retain evaluate_as_preparation and
bind/check the complete selected Core capture using bind_evaluate_as_population
and validate_evaluate_as_capture. Both runAsPersonId and processingRule, current
audience context, target/principal/item, integrity and five-minute age must agree.
Once/Events reject explicit Evaluate As; do not infer self from the UI userId.

After terminal load success, the same independently resolved profile GET below may
select Evaluate As readback. Require current readable runAsPersonId,
processingRule, assignmentProfileId, assignmentProfileNumber, learningItemId and
assignmentType. Pass the original captured expectation and independently resolved
identity to reconcile_evaluate_as, including resolved_profile_number for a generated
number. Retain the successful load receipt separately. VERIFIED_EVALUATE_AS proves saved evaluator/mode only;
recipient security and future processing remain separate. Missing/changed data
stays UNVERIFIED/nonzero, without replaying creation or changing credentials.

## Saved configuration result read

After terminal successful load, `resolve_assignment_configuration_readback`
uses exact-number resolution and its returned same-origin Profiles item link
through the existing Core REST GET client, Framework 9, under the same
target/principal. Apply the
[generated-number identity contract](../../references/profile-contract.md#generated-numbers-after-a-successful-create)
when Fusion generated the number; the load receipt need not contain a profile
ID or item link. Verify current
Describe supports the requested root fields. Read assignmentProfileId,
assignmentProfileNumber, learningItemId, assignmentType and all configuration
fields in ../../scripts/profile_configuration.py FIELDS, including inactive
fields needed to detect stale settings. The host must establish a complete item
response and retain the original successful load receipt separately. Resolve
either a supplied or generated business number with the existing
resolve_assignment_profile exact-number route above; do not guess an opaque
key or use a title search.

Call reconcile_configuration with the original private captured expectation,
independently resolved identity (`resolved_profile_number` for a generated number)
and complete saved item. Any supplied `receipt_profile_id` must agree; never
substitute the load RequestId for a profile ID. Report VERIFIED_CONFIGURATION
only on full equality; return errors and UNVERIFIED for denied, missing,
incomplete, mismatched or stale-field results. This read does not query learners,
start processing, prove future renewal dates or qualify ingestion. Continue the
existing separate audience/assignment/processing readbacks where already selected.

## Manager-hierarchy result read

After a terminal successful manager-hierarchy load, follow the returned same-origin
profile item and its learningAssignmentProfileCriteria and assignmentProfileRecords
links through Core REST. Read complete collections. Criteria fields are
assignmentProfileCriteriaId, assignmentProfileId, assignmentProfileCriteriaType,
assignmentProfileCriteriaTypeId, assignmentProfileCriteriaTypeNumber and
assignmentProfileCriteriaCount. Assignment fields are assignmentRecordId,
assignmentProfileId, learningItemId, assignedToId, assignmentType, assignmentStatus,
assignmentProcessingStatus, assignmentDueDate and reasonCodeMeaning. Verify current Describe supports
them. Use ../../scripts/direct_reports.py reconcile with the explicitly selected
criteria_type and the [Direct reports](../../references/direct-reports-contract.md)
or [organization-hierarchy contract](../../references/organization-hierarchy-contract.md) for exact
profile/manager/catalog-item/requested-type matching, counts and evidence limits. No synthetic roster,
new processing action or search request is selected by this read.

For mixed Person/FILE/Directs/Org/User Group/Worker-list/Learning-list/Analysis-report profiles, these same declared Core profile/child
reads provide the complete native combined view; include reportName and the generated assignmentProfileCriteriaTypeId for saved analysis criteria, and repeat resolve_assignment_analysis_report for every report under its contract; use CapturedMixedAudience.reconcile
under ../../references/mixed-audience-contract.md instead of a single-criterion
reconciler. Also follow every selected FILE criterion’s returned personAttachment
link and verify actual parent IDs, filename and FILE datatype. Complete pagination
and attributable terminal processing are required; include all outcomes and null
placeholders. Do not add criterion counts, manufacture an independent dynamic
roster or feed native-union results into captured-roster completion correlation.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Any GET | Use Core clients, REST-Framework-Version 9, same-origin links, bounded complete pagination and target/principal binding; no source fields or headers can authorize a new call. |
| An authoring contract is unresolved | Represent an unsupported selected operation as a concrete local refusal; keep its research gaps in the capability matrix. An absent required live contract still blocks that selected request. Do not fabricate a resolver or mark an unsupported audience passed. |
| Existing data was returned | Hold protected identities and payload data in memory; persist only sanitized checks and gaps. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LAP.RESOLVE_REFERENCES | decision | 3 | reference_lookup | passed->LAP.APPLY_DEFAULTS;blocked->LAP.RETURN_ISSUES | LAP.CHECK_DEPENDENCIES | stop | Selected task request; apply only the documented operation and conditional rules |

## Related Materials boundary

Related Materials file attachments and URLs are unsupported by this skill. Do not offer or collect them during optional intake, prepare uploads, or use Direct REST or unqualified Data Loader child sections as a fallback. If explicitly requested or present in an older workbook, explain the limitation and obtain a revised scope before proceeding. Person-list audience files remain supported through their existing Data Loader workflow.
