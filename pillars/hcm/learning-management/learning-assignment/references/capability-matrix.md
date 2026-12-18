# Learning Assignment coverage and remaining contracts

Released Directs/Org creation uses [the native hierarchy policy](released-create-compatibility.md)
when no advance population requirement was selected. It preserves the established
Core route and after-load verification with partial requirements audience compliance.
Strict pre-submit population verification remains blocked without its qualified
reader. Known target-specific failures and all other operation gates remain.

The selected canonical skill is `hcm.learning-management.learning-assignment`.
The two generated task boundaries preserve the approved taxonomy: P1, stage 3,
ordered step 10, Learning Assignment Task List; no functional-area dependency is
listed. Task display sequences 34 and 35 are catalog order, not an execution
sequence. Both tasks are available Y, FSM export/import N and CSV support N.
The complete [taxonomy and foundation inventory](foundation-inventory.json)
retains both tasks, all nine foundation dependencies, 42 profile-option codes
and 38 Common lookup types. These Learning-wide allowlists are conditional;
read only applicable codes through their owners.

## Authored scope

The [administrator create matrix](administrator-create-contract.md) is the current
execution scope: required/voluntary, Once/Continuous, course/path/self-paced,
plus [Events with Once processing and specific Required deadlines](event-create-contract.md), with
Person, file, Direct reports or Org criteria, including combinations in one
profile under [the mixed-audience contract](mixed-audience-contract.md). Empty/root-only ordinary profiles are blocked. The added
combinations have source and regression evidence; historical live acceptance
below remains limited to its stated cases. No actor/lifecycle/provider expansion
is implied. Required due rules and effective Continuous withdrawal remain mandatory; current product defaults may supply omitted configuration values with origins disclosed.

Delivery status is **Partially available** as of 2026-10-30: route catalog-assignment
requests to the Profiles child for intake and operation-specific preflight.
The controlled administrator voluntary single-individual course scenario has
verified readback. Administrator voluntary once/file creation also has live profile/attachment and complete learner-outcome readback: three Active assignments and one duplicate error. Administrator voluntary once/direct-report creation now has live acceptance: the corrected source omitted the generated criterion ID and produced five Active/Created records matching the server audience count. A separate administrator voluntary Once organization-hierarchy create verified one Active profile and 27 unique Active/Created records against the server count. See [Direct reports](direct-reports-contract.md) and [organization hierarchy](organization-hierarchy-contract.md) for the independent-roster and processing/search limits. The Profiles graph is authored and ready, with normal execution restricted by selected-scope guards. The native Records plan checks each selected operation against the target's template and qualified administrator export. Neither graph readiness nor earlier acceptance authorizes a new load. The Learning Records business workflow prepares native stages and compares independently qualified exports. Live execution requires the applicable target evidence.

| Requirement | Built in this package | Execution qualification still required |
| --- | --- | --- |
| Profile create | Exact registered object, current-state duplicate identity check, business validation and Core Data Loader handoff; controlled administrator root and single-individual continuous course create/readback, plus once/file creation with partial learner outcomes and once/direct-report and once/organization-hierarchy creation with complete server-count reconciliation, verified | Other audiences, initiating actors and current target metadata/access/readback; required/Continuous/path/self-paced support follows the current matrix |
| Event profile create | Existing Event identity through the Events owner, including assignment-owned [exact-title discovery and selected identity verification](event-title-lookup.md); Required/Voluntary Once, specific Required due dates, released single/mixed audiences and generic eLearning profile readback under [the Event contract](event-create-contract.md) | Current target eligibility, access, metadata and full processing/readback; no live Event assignment acceptance claimed. Continuous, relative deadlines, renewals and capacity increases are blocked |
| Profile edits | Sparse changes; continuous profile guard; independent current identity | Current update mapping and effective-date behavior |
| Profile cancellation | [Core Data Loader cancellation](../learning-assignment-profiles/references/data-loader-cancel.md): one root PATCH, Active Once/Continuous to Inactive, current reason, Withdrawn/Incomplete and explicit history effect; single Core approval, reserved attempt and full assignment/history readback. Offline Core capture/ZIP regressions pass. | Current root registration, reason eligibility, access, successful import and complete product readback; live tenant cancellation acceptance remains unverified |
| Profile processing | Separate item action, approval, returned job tracking and business-result reconciliation | Deployed action signature, returned job/status contract and assignment expansion readback |
| Individuals | Person identity and individual criteria code; corrected full-name component, root linkage and one matching Active learner assignment verified in a scoped administrator course test | Target-specific current identity/role checks and other actor/item scenarios |
| Uploaded person lists | File preparation supports explicit person IDs or numbers, scoped exact resolution, single base64 FILE encoding, three-section native creation-source mapping with verified LOCAL/PARENT keys, Core-captured-row validation and full learner-set reconciliation; inline methods remain distinct | Current tenant policy/limits, current native key metadata, privileges and applicable file policy on the current target; once/file expansion and duplicate reporting passed; inline serialization remains pending |
| Worker assignment filtered lists | Existing name/native number resolution, current audience-selection access, object/subscriber/active checks, dynamic native single/mixed preparation, exact capture and complete outcome checks under [worker-filtered-list-contract.md](worker-filtered-list-contract.md) | Current target metadata and approval; no live filtered-list assignment or future Continuous cycle acceptance claimed; strict advance-population provider remains separate; definition authoring stays with HCM Tool |
| Learning assignments filtered list | Existing exact name/native number, Learning selection access and LEARNING_RECORDS/LEARNING_AUDIENCE eligibility; native single/mixed preparation, capture and complete outcome checks under [learning-filtered-list-contract.md](learning-filtered-list-contract.md) | Current target metadata and approval remain required; live create/future-cycle acceptance and strict advance-population provider remain unverified; list definition authoring remains unavailable |
| Manager hierarchies | Administrator required/voluntary Once/Continuous course/path/self-paced create with one explicitly selected ORA_DEST_DIRECT or ORA_DEST_ORG criterion; current root identity and parent import-key mapping; generated criterion ID omitted; complete server-count reconciliation verified for five direct-report and 27 organization-hierarchy Active/Created records | Current target scope/access and complete readback remain required. Required/Continuous/path/self-paced creates follow the current matrix; mixed criteria use mixed-audience-contract.md; other actors remain unqualified; server-count verification is not an independent hierarchy roster |
| User groups | Existing exact name/number resolution, title/number/available participant count, complete active processed membership and profile-level nonempty validation, private-manager checks, native group criteria and connected single/mixed preparation/readback under [user-group-contract.md](user-group-contract.md) | Current target Describe/loader/access and processing/result-view qualification; no live group-assignment or future Continuous cycle acceptance claimed. Missing groups route to Learning Audience / Manage User Groups without creation |
| Analysis reports | [Exact catalog lookup, native name-only preparation, single/mixed capture, batching and complete readback](analysis-report-qualification.md) through the declared Core query and loader routes | Current target schema/access and first live processing acceptance; strict secured PersonID preview remains a separate provider gate |
| HDL records create | Native LearningRecord route, field/enumeration/date/duplicate checks | Native metadata, item and duplicate baseline, load/readback acceptance |
| HDL records update | Exact identity, unchanged invariant values and renewal transition restrictions | LR-BASELINE and current native template |
| HDL records withdraw | MERGE status, reason/comment/date validation | LR-BASELINE and target acceptance |
| HDL records delete | Logical Deleted status through MERGE; reason/comment/date and readback requirements | LR-BASELINE; permanent purge is a separate unselected operation |

The pure Python helper performs business checks on already captured rows.
It does not parse sources, construct payloads, execute a load, authorize calls,
or attest the Core capture. It returns issue codes without learner values.
The Markdown rules, current metadata and Core checks remain mandatory.

## requirements implementation additions — 2 November 2026

The [business intake and proposal workflow](profile-requirements-preparation.md) now includes
a downloadable workbook, bounded CSV/XLSX/source-table parsing, current-default
origins, roster resolution, versioned proposals and valid subsets. The
[renewal/validity business model](profile-renewal-business-rules.md) validates
all three rule groups. Its connected configuration adapter now prepares all three
native groups plus validity/prior-completion settings against fresh current
schema/choices, checks UI calendar nonoverlap, compares Core-captured rows and
reconciles saved settings. Live target acceptance and future renewal/fulfillment
verification remain pending.
[Audience preparation](profile-audience-preparation.md) includes multiple Person
criteria construction/readback and a secured-population evidence comparator.
Mixed Person/FILE/Directs/Org definitions have one-root composition, exact capture
and native combined-union readback under the mixed-audience contract. Hierarchy
mixes retain partial requirements audience compliance without an advance secured preview.
Existing groups now follow [their connected contract](user-group-contract.md),
retaining native references rather than flattening current participants. Existing Worker and Learning lists and analysis reports use their declared current-reference and native-expansion contracts. A pure callback result does not
attest security, and none of these additions proves expanded live acceptance.
Connected preparation retains explicit blockers for missing advanced-rule evidence,
exact scheduling, optional DFF children and prerequisite/initial
status overrides instead of omitting requested settings.

Related Materials file attachments and URLs are unsupported by this skill. Do not offer or collect them during optional intake, prepare uploads, or use Direct REST or unqualified Data Loader child sections as a fallback. If explicitly requested or present in an older workbook, explain the limitation and obtain a revised scope before proceeding. Person-list audience files remain supported through their existing Data Loader workflow.

## Pending contracts

Assignment-profile post-load/explicit-process orchestration now includes
automatic bounded monitoring and a qualified incremental bulk-ingestion handoff.
See [processing and incremental ingestion](processing-and-ingestion.md).

Profile creation also includes a separate, conditional entire-index ESS ingest
for `fa-hcm-learningassignmentprofile`, disclosed in the combined create approval.
It follows successful creation and exact profile/criteria/attachment readback,
with no dependency on the learner-processing ESS ID or incremental batch name.
See [profile search indexing](profile-search-indexing.md). One job covers the
create load; current target job/privilege and duplicate checks remain mandatory.
Offline helper tests establish orchestration only; live profile-index acceptance
and search visibility remain unverified until a target execution/readback.
Local fake-clock/mock tests establish sequencing, stop/resume and duplicate
prevention only. Deployed job application/parameter evidence, batch attribution,
search-contract qualification and approved live acceptance remain per-target
checks; these changes do not clear the pending contracts below.

| ID | Simple description | Owner and next action |
| --- | --- | --- |
| LAP-CHILD-NAME | A controlled single-individual load failed with zero loaded: invalid payload property learningAssignmentCriteria. APEX Resource Name, current Describe and the successful HAR use learningAssignmentProfileCriteria; the then-registered discriminator was the shorter name. Exact-number readback found no profile. After the user corrected the identifier, fresh Core schema/template metadata confirms the full name and preserved attachment ancestry; the separately approved retry succeeded with one loaded and zero failed. Complete readback verified the profile, one linked individual criterion and one matching Active learner assignment. | Resolved for this corrected single-individual course scenario. Block any recurrence of the old effective property. See registration-findings.md; other audiences and attachments remain separately qualified. |
| LAP-METADATA | Qualified administrator voluntary create now uses current Describe and its advertised processingRuleVA LOV, exact external Once/Continuous codes, full registered section names and verified LOCAL/PARENT source keys. Individual/continuous, file/once, direct-reports/once and organization-hierarchy/once mappings have live acceptance. Both no-attachment hierarchy sources omit their generated criterion ID. | Closed for these create mappings, subject to current metadata/identity checks. Other actors, unsupported audience methods and lifecycle handling remain runtime qualification blockers; mixed Person/FILE/Directs/Org uses its selected adapter; required/Continuous/path/self-paced creation follows the source-backed matrix; never translate codes to Y/N. |
| LAP-PERSON-LIST | Once/file administrator voluntary course creation passed live loader and complete profile/criterion/attachment/learner readback. Four exact intended learner records were returned: three Active/Created and one Duplicate assignment error. The saved FILE metadata and 64-byte length matched; server FileContents bytes were not returned. | Release the tested create mapping with current checks and one normal Core load approval. Keep per-target policy/limits checks, captured-baseline lifetime and partial-error reporting. Inline lists and larger-scale qualification remain separate. Continuous creation follows the current matrix; future processing and ingestion/search remain separate. |
| LAP-DIRECT-REPORTS | An approved once/direct-report trial failed with 27127 / AssignmentDestinationDEO gaps or overlaps and no saved profile. After omitting the optional generated criterion ID, a fresh approved load passed: one loaded, zero failed, correct Active profile/manager criterion and five unique Active/Created records matching server count. | Released for administrator voluntary Once course create with one ORA_DEST_DIRECT criterion under current target checks and normal Core approval. No audience/readiness waiver is needed. Preserve independent-roster, ESS and search limitations; Continuous hierarchy support now follows the source-backed matrix; future processing remains unverified. |
| LAP-ORG | A separately approved administrator voluntary Once course create with one ORA_DEST_ORG criterion passed: one object loaded, no loader errors, Active profile, exact root criterion and 27 unique Active/Created records matching server count. The source omitted the generated criterion ID; Self attribution and a blank due date were selected. | Released for this administrator voluntary Once course hierarchy scope with normal unwaived Core checks and approval. Keep current target checks, full readback, independent-roster and processing/ingestion/search limitations. Continuous support follows the source-backed matrix; mixed criteria use the mixed-audience contract and have no live combination acceptance yet. |
| LAP-ANALYSIS | Native existing-report creation is connected through the source-qualified catalog POST reader and existing Core loader workflow. | Current target schema/access and full processing/readback remain required. Strict advance-population preview is blocked without a separately qualified secured PersonID provider. No live report-profile acceptance claimed; see [report contract](analysis-report-qualification.md). |
| LR-METADATA | Verified on the test pod on 24 November 2026. The Learning Record template had 53 fields. After Update Attributes, the V3 attempt, legacy item and noncatalog item templates downloaded with 24, 25 and 34 fields respectively. | The earlier download failures are resolved. Check the selected object's current template at execution. Existing-record and saved-result checks are tracked under LR-BASELINE. [Learning Records execution and evidence contract](../learning-records/references/record-workflow.md) |
| LR-BASELINE | Native administrator identity/renewal/duplicate checks and Deleted-state readback have no qualified automated reader. | Learning/BI/Core: qualify the Oracle Learning Item Report / Assignment Report or equivalent exact administrator export; bind native HDL keys and independent result verification. A learner transcript is insufficient. |
| LR-DATES | Published HDL historical-date rules differ from the profile workflow's past/present/future start-date capability. | Learning SME/QA: apply the published native HDL rules and qualify target/template-specific exceptions before allowing future-dated native rows. Do not transfer profile rules to HDL. |
| LA-ACCEPTANCE | Preserve prior failed/root-only/single-individual checkpoints. The once/file run verified attachment linkage with three successes and one duplicate; the later once/direct-report run verified five Active/Created records and the separate once/organization-hierarchy run verified 27, each against its exact criterion and server count. | Qualified create paths plan without override. Broader lifecycle/actor/audience cases remain unreleased; partial business failure must stay visible and must not trigger replay. |

The Profiles task now compiles and plans without a readiness override. Its authoring graph is complete, while full requirements delivery remains partial: `validate_execution_scope` releases the documented administrator create
matrix, with exact catalog and due-rule checks, while inline lists and other unqualified cases
return explicit local blockers when selected. No unselected method blocks a
qualified file create. Research gaps remain in this matrix rather than as
unfinished executable lookup fields. Do not mark an unsupported case passed or
invent its provider. Native Learning Records requires a qualified operator export, current native template and `record_capture.review_capture` before preview. Profiles requires
`validate_load_readiness` on the actual Core plan and final task-rule results;
readiness and rule-result waivers are not selected. Resolve the original findings
before requesting Core's unchanged preview and its single normal approval.

## Foundation ownership

| Foundation | Owner | Condition |
| --- | --- | --- |
| Application Profile Option | core.fusion-api.apps-common.profile-options | Exact required option and level; no blanket enablement |
| Application Lookup | core.fusion-api.apps-common.lookups | Exact enabled/effective type and code |
| Application Value Set | core.fusion-api.apps-common.value-sets | Consuming requirement identifies the value set |
| Application Flexfield | core.fusion-api.apps-common.descriptive-flexfields | Exact context/segment/deployment; legacy baseline name is not another executor |
| Data Load and Migration | core.data-loader | Registered REST profile or native HDL record operation |
| HCM Security Profile | hcm.hcm-security.hcm-security-profile | Baseline marks manual; attributable person scope evidence |
| Visual Builder and Redwood Extension | Common Applications / ApplCore; manual provider gap | Only requested page/rule/agent extension requirements |
| HCM Filtered Lists | HCM Tool; shared definition provider unavailable | Existing-list selection is a bounded consumer read; new definition management stays blocked |
| HCM Data Role | hcm.hcm-security.hcm-data-role | Exact role/profile assignment evidence; no automatic grants |

A baseline Cleared marker records planning disposition, not current provider,
tenant, privilege or live-execution readiness. Common's documented provider
workflows own shared setup; this package does not duplicate them.

## 3 November live renewal/validity qualification

Four corrected loads saved ten profiles with matching captured settings. Five
Learning Path learner assignments were verified Active/Created. One Course
recipient was rejected as an identified duplicate. Three other Course profiles
remained New after their exact processing jobs finished with same-item concurrency
warnings; the referenced blocking job later succeeded. Two self-paced profiles
saved their settings/criteria, but returned three ORA_ERROR placeholder entries
without assignment, learner or item identities even though their exact ESS jobs
succeeded. Two further self-paced cases were held without upload/submission.
These are partial target results, not blanket fulfillment acceptance.

The new [item-aware batch planner](profile-batch-contract.md) prevents the observed
same-item request pattern locally and declares processing barriers across loads.
It preserves all requested profiles and requires independent owner bindings.
Its corrected same-item execution and complete active-item-reader coverage remain
live qualification work. Existing skipped jobs are not automatically reprocessed.

These historical results do not impose a permanent self-paced creation ban.
Apply the canonical [target incident and requalification policy](target-incident-requalification.md)
to current project evidence: establish the target and demonstrated affected scope,
hold applicable unresolved submissions, and permit one isolated post-fix verification
when the relevant correction is verified deployed and all normal checks pass.
The user's current single request can serve as that verification through Core's
unchanged preview/approval. Only complete successful learner reconciliation can
release the tested scope. Preserve old outcomes; never substitute another family,
fill missing identities from expectations or equate ESS success with learner success.
Actual prior-completion handling, subsequent renewal cycles, ingestion and search
visibility remain unverified. Local tests do not replace those observations.

Earlier target metadata advertised the single-item POST `process` action with
no parameters, action JSON media type and a BigInt-formatted string result.
The [10 November trace](profile-source-contract.md#creation-and-explicit-process-contract--10-november-2026) additionally supports the observed number/no-format representation
of the Java Long return. Creation validates profile/processing-rule metadata
without requiring this separate action; explicit processing selects its own
signature and exact returned-job-ID checks.
This is signature evidence, not operation-specific privilege evidence or consent.
The installed Core Role Access Check currently contains only its SKILL.md
contract, without an executable privilege reader. A host without another qualified
Core implementation must record that recovery-preflight gap and stop before a
process mutation, as required by repository workflow enforcement. Preserve the
existing profiles; do not use a guessed ESS submission or direct REST call to
bypass the missing prerequisite. Process approval remains separate from create.
