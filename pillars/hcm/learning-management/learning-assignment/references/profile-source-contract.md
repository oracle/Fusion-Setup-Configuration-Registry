# Assignment Profiles source findings

Use these findings for business preparation and adapter development. They were
inspected through Claw on 2 November 2026. UI source is
`Main-HCM-Learning/learning-administration-ui`, branch `main`; server source is
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`. Correspondence to a particular deployed
test environment is **unverified**. Source behavior does not establish a supported
public integration, current effective defaults or authorization.

## Renewal preparation

The profile layout
and submission cleanup
establish the native groups below. Layout JSON/HTML last modifying commit:
`0ef7b16f60fcd2e826f4f433a0baca634af11468`; submission module:
`e62fd0ba8f307a22ad3f1bdda95af9a3d0727851`.

| Business rule | Native period | Due group | Opening group |
| --- | --- | --- | --- |
| Due on a specific date | ORA_ANNUAL_DUE_DATE | cadence in dueInNumber/dueInUOM; dueOnDay/dueMonth | offset in reassignNumber/reassignUOM; renewalOption |
| Starts on a specific date | ORA_START_SPECIFIC_DATE | window in dueInNumber/dueInUOM | cadence in reassignNumber/reassignUOM; reassignOnDay; reassignOnMonth for Years only |
| Due relative to most recent completion | ORA_REL_TO_PRIOR_COMPLETION | interval in dueInNumber/dueInUOM | offset in reassignNumber/reassignUOM; renewalOption |

Monthly starts use ORA_START_SPECIFIC_DATE with ORA_MONTHS, not a fabricated
fourth user choice. Fixed starts omit renewalOption and due calendar fields;
completion-relative rules omit both calendar groups. Enabling renewals omits
independent validityPeriodExpiry* fields. Do not silently drop an explicit
conflicting request: retain it for correction before construction.

The layout validator,
last modifying commit `884bca13cc05c97fee5946b2ab5622bc8d65067e`, requires a
strictly shorter due/start window than the corresponding cadence. The helper
checks equal units exactly. With an aware current instant and validating user's
IANA zone, it also follows the source's Date.setMonth/setFullYear overflow and
elapsed-day ceiling for cross-unit validation. This is UI nonoverlap validation,
not the scheduler; never substitute fixed 30-day months or 365-day years.
The annual picker uses February 28 as its maximum. Monthly day 29–31 carries
the explicit last-day behavior in the form.

`validate_renewal` now returns a native_candidate for a valid structured group.
Connected [configuration preparation](profile-renewal-business-rules.md) merges
it privately only after checking the current writable schema, complete fresh
choices and validation context. It detects explicit native conflicts and removes
obsolete inherited fields. Compare the exact Core-captured configuration before
Core preview/approval and independently verify saved settings after load. The
adapter does not execute a load or prove future renewal fulfillment.

## Defaults and validity

The same inspected layout's dueDateTypeSDP and ongoingDueDateTypeSDP (lines
1686–1711) use ORA_WLF_ASSGN_DUE_DATE_RULE and
ORA_WLF_ASSGN_DN_DUE_DATE_RULE respectively. Current Describe may expose these
writable mode fields without attribute LOV annotations. In that case use the
same source-qualified commonLookups owner route as the completion-policy fields;
do not infer a missing LOV link, interchange initial/ongoing lookup types or
skip current selected-code validation. A newly advertised different LOV requires
contract review before using this no-LOV path.

Initialization
evaluates resolved Redwood metadata with Legal Employer and Business Unit context.
Selected-item inheritance
reads learningCatalogItemDetails, resets validity/renewal groups, then copies the
selected item's values. This explains the two evidence sources the default
resolver needs. The [selected-item reader](profile-item-defaults.md) now connects
the item detail read to Core-backed preparation; tenant/contextual metadata-rule
evaluation still has no effective reader in this skill.
Do not substitute a Describe default or delivered fallback for those observations.

The UI's calendar expiry contains number/UOM plus day/month, including Calendar
Years. An explicit ISO date business instruction is not automatically equivalent
to that recurring calendar configuration. Retain the instruction until its
specific meaning and native mapping are established. Relative validity and
prior-completion duration controls use Days 1–9999, Months 1–99, Years 1–10;
these bounds are now enforced by the business helper.
The configuration adapter now maps this recurring calendar group explicitly;
current-target codes and live persistence still require qualification.

Server create validation is in
LearningAssignmentProfilesVOImpl,
lines 728–847. It defaults omitted processing to Once, frequency to Default,
validity to after completion/Never and retake to Reassign. Its existing-completion
fallback depends on Required/Voluntary and differs from the UI initialization's
fallback. Therefore server fallback values must not stand in for UI effective
defaults. Lines 800–817 reject cancellation controls on create; the local policy
now rejects those before Core capture. Server named label/revision is unknown.

Live readback on 3 November exposed the server's distinct response shape. In
AssignmentProfilesProcessor,
lines 134–254, annual due stores expiry rule Date and Calendar Years; relative
completion and fixed start store relative expiry with the renewal due unit.
Only Months stores the public raw expiry number; Days and Years use other
internal columns. The
public row getters
(1674–1707, 2038–2173) expose these raw expiry fields alongside transformed
renewal fields, while masking expiry day/month when renewals are enabled.
`reconcile_configuration` checks that exact derived response shape; it does not
send independent expiry values on a renewal POST, which row validation at
4165–4173 rejects. Missing or inconsistent derived values and unexpected
expiry anchors/day/month remain mismatches.

The same create validator at 825–828 sets existingCompletionValidityRule to
ORA_ALLOW_LEARNER_CLAIM_COMPL for Don't reassign. The readback accepts only that
exact additional default when the captured retake rule is ORA_EXEMPT_LEARNING.
It does not replace an explicit requested policy. Source index observed
2 November 2026 18:54:55 UTC; deployed revision correspondence remains unknown.

## Processing warnings and record placeholders

The live same-Course warning is explained by
ReconcileWorker.java:149–186.
It rejects concurrent processing for the same profile or learning item. Separate
recipients do not remove the item lock. Apply the item isolation and processing
barriers in [batch preparation](profile-batch-contract.md).

EventEOImpl.java:2737–2751
passes profile ID in submit.argument1, learning-item ID in submit.argument10 and
RECONCILE_DESTINATION_AND_ASSIGNMENT in submit.argument2. Under the user-selected
read-only recovery workflow these parameters, exact job definition and original
load occurrence correlated the actual processing jobs. Never correlate using
the most recent job alone, or treat loader IDs as ESS IDs.

AssignmentProfileRecordsVO.xml:111–168
outer-joins WLF_ASSIGNMENT_RECORDS_F. For an Active profile with no joined record,
its CASE expression emits ORA_ERROR, while assignment-record, learner and item
identities remain null; reason is populated only for an actual errored record.
This explains the observed response shape, not the underlying absence of a
joined record. The Person comparator returns PERSON_ASSIGNMENT_IDENTITY_UNAVAILABLE
with verified profile/criteria but an unverified business outcome. It must not
fill those missing identities from captured recipients or count them as verified
per-learner failures. ESS success does not establish assignment creation.

The subsequent source trace does not establish a blanket self-paced exclusion.
ActiveReconcilableMinusActiveAssignmentRecordsVO.xml:26–100
selects included persons minus exclusions and reconciles existing records.
ReconcileAssignmentAMImpl.java:1005–1020
selects the offering record view for Class or course-associated learning, and
the general learner record view otherwise. The digital-learning flag observed in
ExpansionWorker.onWorkDone gates postprocessing; that observation alone does
not establish a prerequisite for record creation.

ExpansionWorker.java:258–291
catches batch exceptions, records a failure flag and can continue. The parent
completion path
collects that flag, while the ordinary non-delete
profile status update
sets Active without requiring a created-record count. Record validation errors
are also caught in createAssignmentRecords (138–221). These are possible
mechanisms for successful processing with missing learner records, not proof
that any particular branch executed in the target. Require correlated runtime
diagnostics and independent record readback before selecting a root cause,
changing payloads, enabling a feature or retrying an affected scope.

These sources were inspected at index 3 November 2026 03:57:41 GMT. Exact source
revision correspondence to the target remains unverified; retain that limitation.

## Completion-feature audit schema

The completion feature SDD
(version 52) defines catalog attributes learningItemSupportedEvents,
learningItemCompletionSignalCondition and learningItemBadgingPolicy. The
requirements
(version 25) triggers its workflow for supported completion statuses. These
catalog settings are not additional Assignment Profiles create fields or a
general prerequisite for assigning learning. Do not add or enable them to work
around an assignment-creation failure. Older test plans and payload names must
be checked against current SDD, Describe and deployed UI/model compatibility;
the rename is tracked in implementation requirement.

The 3 November 2026 source snapshot had a concrete base/shadow mismatch. The
base table
declares COMPLETION_WORKFLOW_ENABLED, SUPPORTED_EVENTS,
COMPLETION_SIGNAL_OPTION, BADGE_AWARD_POLICY and BADGE_AWARD_POLICY_DETAILS.
The complete
shadow-table definition
omitted all five. The
entity mapping
explicitly selects WLF_ASSIGNMENT_RULES_ for auditing. The object names observed
in these files are WLF_ASSIGNMENT_RULES and WLF_ASSIGNMENT_RULES_; do not silently
substitute a similarly named _F object in a diagnostic or repair.

Review on 10 November 2026 confirmed the source correction for source requirement /
Bug 40248031 (`apathane_bug-40248031`). The shadow definition at revision 3,
dated 4 November, includes all five columns with the matching base types and
sizes. The complete 8 November 07:01:31 UTC index contains 133 base columns and
136 shadow columns: no missing base columns or type/size differences, plus
AUDIT_ACTION_TYPE_, AUDIT_CHANGE_BIT_MAP_ and AUDIT_IMPERSONATOR_. The historical
source omission is therefore corrected in that index. Qualify the selected
environment's deployment separately; a merged fix or patch notice for a different
Bronze environment does not establish that target's schema or test outcome.

The earlier ORA-00904 audit insert naming COMPLETION_SIGNAL_OPTION has a
source-backed schema-mismatch explanation. This does not establish a rollback,
failure of a particular learner worker, or source-to-target revision parity.
The Learning audit TDD
and ApplCore uptake guide
require generation of the shadow object and its EO mapping. Route a confirmed
deployed mismatch to the product schema/environment owner for supported source
and deployment correction. A policy refresh is not evidence that missing
physical columns were created. Preserve the normal process/log, privilege and
independent learner-readback checks. Source correction alone does not release
an incident, authorize schema changes, or justify disabling auditing. When the
relevant correction is verified deployed to the selected target, use the canonical
[target incident and requalification policy](target-incident-requalification.md)
for one isolated post-fix verification through normal Core validation and approval.
Record target deployment and functional outcomes in the project; only verified
learner results release the tested scope.

## Extra fields, materials and audiences

### Audience selection versus expanded membership

The captured `saveLearningAssignmentChain.js` at last-modifying commit
`e62fd0ba8f307a22ad3f1bdda95af9a3d0727851` validates the form, rejects an empty
`selectedAudienceArray`, builds the profile and criteria payload, and invokes
`learningAssignmentProfiles/create_learningAssignmentProfiles`. That save chain
contains no expanded-population preview call. The corresponding
`assignment-details-page.js` builds Directs/Org criteria using the selected
manager's business number. Its learner-download helpers require a saved profile
and generated criterion identity; they do not establish a pre-create preview.
The inspected files do not prove that no other supported preview exists.

These observations agree with the recorded Directs/Org acceptance based on
Fusion expansion and after-load reconciliation. They do not satisfy the newer
requirements preparation requirement for current secured membership before proposal.
The live requirements,
version 7 (updated 2 November, retrieved 3 November 2026), explicitly requires a
supported preview or equivalent secured validation before submission, with a
count and evaluation time. This requirement is not merely an inference from
the phrase nonempty audience. It permits equivalent secured validation; it does
not establish an endpoint, authorize a broader workforce search, or require
pretending that a speculative preview service exists.
Treat this as a consumer-contract gap, not a Fusion rejection, a bad manager ID,
or evidence that the native hierarchy create mapping stopped working. For strict requirements mode, resolve
the requirement with a qualified reader. The
[released policy](released-create-compatibility.md) explicitly restores native
hierarchy expansion with partial requirements disclosure, without claiming to meet the
advance-population requirement. Do not fabricate a preview from a manager lookup, post-load
export, raw workforce hierarchy or caller-supplied success flag.

### Located preview service and qualification limits

Fresh authenticated Chrome inspection on 3 November 2026 found a concrete
unsaved-condition preview in the same Learning administration repository:

- `learning-criteria-list-details-page-chains/fetchForPreview.json` (lines 7–11)
  calls the metadata-selected searches endpoint with the page's condition array.
- `learning-criteria-list-details-page.js` (72–156, 1208–1258) constructs the
  request and selects `WorkerListSearchesJsonDef/post-workerListSearches` for
  `WORKER_ASSIGNMENT_EXTRACT`, subscriber `LEARNING`. `DirectManager` and
  `HierarchyManager` are WorkerLOV filters carrying **AssignmentId**, not the
  native profile criterion's manager PersonId. The UI preview requests 500 rows.
- `services/self/WorkerListSearchesJsonDef/openapi3.json` declares POST
  `/workerListSearches` with `actionHint=getMany`. The inspected UI files report
  revision `e090bc52313787ca05c8db960166dad505a1a732`, index 3 November 03:06:11 UTC.

The server's `WorkerSearchesV2Handler.handleWorkerListSearches` (360–445) uses
`/hcmRestApi/redwood/11.13.18.05/workerListSearches`. Invalid subscriber input can
return an empty result. The ordinary branch starts at offset zero; the large
limit branch uses extraction/scroll. `WorkerListSearchesUtil.parseESResponse`
(141–234) emits assignment rows and counts filtered assignments in totalResults;
it can return PersonId when explicitly requested. Extraction identity/expiry
must be handled through the actual supported contract. Do not invent offset
paging, treat a 500-row UI preview as complete, or report assignment counts as
unique eligible people.

The inspected handler falls back to public data security unless another context
is established. Subscriber `LEARNING` alone therefore does not prove Learning
assignee authorization or effective Evaluate As parity. In contrast, the existing
Learning Audience workersLov scope `WlfLearningAssigneeByAdmin` maps explicitly
to `FNDDS__WLF_VIEW_LEARNING_RECORDS_BY_ADMIN_DATA__PER_ALL_PEOPLE_F` in
`WorkerLovFndDataSecurity.xml` (49–52). `EvaluateAsSearch` in
`WorkerSearchesV2SecurityMetadata.xml` (137–151) selects who may be chosen to run
as; it is not a declaration that a recipient search runs under that person's
Learning permissions.

Native `DirectsDestinationPersonsVO.xml` (22–45) uses current line-manager
hierarchy rows, level 1, and EMP/CWK/NONW person types. A similarly named
`WorkerAllDirectsLovVO.xml` is not an equivalent recipient enumerator: its
query (48–78) additionally requires each returned report to have reports of
their own. Using it would omit leaf workers. Likewise, do not transfer the
preview filter's manager AssignmentId into a profile's manager PersonId field.

These are concrete implementation leads, replacing the earlier lack of a known
preview service. They do not yet release a live provider. Before connecting it,
establish complete extraction, person deduplication, manager assignment/person
equivalence, the effective evaluator's Learning scope and target compatibility.
The server files were observed in `FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`, index
3 November 07:58:30/09:42:10 UTC; exact target deployment parity remains unknown.

The server's
DFF view link
joins root RequestDetailId to assignmentDFF.RequestDetailId. It does not join
assignmentProfileId to a DFF ID. The loader's current section lacks the necessary
key/reference declarations; qualify that consumer path rather than inventing keys.

The materials view link
joins root assignmentProfileId to attachment-access SourceId. UI submission
groups binaries under visibility ORA_ATTACHMENT_ADMIN_ONLY or
ORA_ATTACH_ADMIN_ENROLLEE in
constructRelatedMaterialsPayload.
These two codes are established. A third visibility and the full loader
container/binary source-row contract are not established by these files.
Related Materials are outside the supported skill scope; source evidence does
not authorize a Direct REST or Data Loader attachment workflow.

The same submission module sends analysis criteria with reportName, filtered
lists with a native criteria ID, and ordinary person/group selections with a
business number. These mappings do not supply authorized result execution or a
complete, eligible pre-submit population preview. Preserve dynamic methods. Existing Worker lists now follow
[their connected identity/access and native-expansion contract](worker-filtered-list-contract.md);
Learning lists follow [their connected contract](learning-filtered-list-contract.md).
Strict advance-population and other missing-provider blockers remain. Evaluate As uses workerSDP/fetchWorkersChain
in the layout; an ordinary person result alone is not proof of the required
Choose Run As scope. The actual worker chain
(last modifying commit `a565aedea1650f905a2b711f758be674b5ede5ce`) calls
WorkerSearches/postWorkerSearches. Its body builder in layout.js lines 154–195
uses securityFilters `{type: PersonSearch, value: EvaluateAsSearch}`, primary
assignment only, assignment types E/C/N, and status ACTIVE/SUSPENDED. The scope
name is now established. This internal service alias is not proof of a supported
current public endpoint; the [Evaluate As consumer](profile-evaluate-as.md) now qualifies the secured V2 route independently. The legacy indexSearch workerSearches route does not apply this security filter. Current target access/shape checks remain mandatory.


## Creation and explicit Process contract — 10 November 2026

Read-only Claw inspection separates profile creation from the explicit Process
item action. This is source qualification, not deployment or live acceptance.

- UI `saveLearningAssignmentChain.js:68–83` calls only the create endpoint and
  navigates back on success. `onRowActionClickChain.js:31–47` separately calls
  Process with the profile number and action JSON media type, then reads
  `response.body.result` as the process ID.
- `LearningAssignmentProfilesVOImpl.java:193–247,439–451` creates the profile and
  registers its event/item/profile context for post-commit expansion. Its
  `afterCommit` comment at 427–429 says job invocation moved to `EventEOImpl`
  for batch commits.
- `EventEOImpl.java:2529–2568` submits ESS after REST commit unless the bounded
  individual-only synchronous conditions pass. Non-individual audiences such as
  Worker filtered lists use the asynchronous branch. Lines 2737–2753 submit
  Process Learning Records with profile ID in argument 1, learning item in
  argument 10 and RECONCILE_DESTINATION_AND_ASSIGNMENT in argument 2.
- `LearningAssignmentProfilesVORowImpl.java:4536–4579` declares `public Long
  process()`, submits the applicable job and returns its ID. The row client
  interface in `LearningAssignmentProfilesVO.xml:2939–2945` also declares
  `java.lang.Long`. Target Describe has been observed as number/no-format as
  well as the earlier BigInt string representation. Requiring BigInt on every
  invocation incorrectly blocks creation on unrelated action metadata.
- `EventEOImpl.java:2567` sets ASSIGNMENT_PROFILE_ESS_JOB_ID; the row's
  `getprocessId()` at 2651–2657 reads that transaction-local property. Do not
  assume a later GET recovers the original job. Missing correlation retains
  the existing continuation blocker/readback limits, without another submission.

Use `validate_profile_describe` for create/reference metadata and additionally
`validate_process_action_describe` only when explicit processing is separately
qualified and selected. `process_request_id` validates an exact positive Java
Long ID from a losslessly parsed Core response; invalid post-dispatch results
require reconciliation without retry. This correction adds no live execution
route, approval waiver or privilege evidence.

Provenance: VBS Main-HCM-Learning, learning-administration-ui main, index
10 November 2026 03:06:08 UTC; both UI files revision
`e62fd0ba8f307a22ad3f1bdda95af9a3d0727851`.
UI creation source (maintainer source evidence retained outside distribution).
ADE series FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64, index
8 November 2026 07:01:31 UTC; resolved label and server file revisions unknown.
Server Process source (maintainer source evidence retained outside distribution).
The ALM connector lacked its configured token, so authenticated browser source
search supplied the evidence. Source-to-target revision correspondence and
explicit Process wire-response acceptance remain unverified.

## Profile access

Reinspected through Claw ADE CodeSearch on 13 November 2026, series
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`, index dated 10 November.
Source-to-target deployment parity and effective child grants remain unverified.

`fusionapps/hcm/components/hcmLearn/src/META-INF/jazn-data.xml`, revision
`/st_fusionapps_pt-v2mibhcmbronze/265` (1 November 2026), establishes:

- Learning Specialist -> Assignment Management duty (2030–2057) -> Manage
  Profiles aggregate (2613–2640) -> `WLF_MANAGE_LEARNING_ASSIGNMENT_PROFILES_PRIV`
  (23155–23170) -> `ManageLearningAssignmentProfiles` invoke and Profiles REST
  create/update (21259–21297).
- Specialist -> Catalog All Items duty (2086–2113) -> View All Catalog Items
  aggregate (4735–4762) -> `WLF_VIEW_ALL_LEARNING_CATALOG_ITEMS_PRIV`
  (24293–24308) -> `ViewAllLearningCatalogItemsByAdmin` invoke (20855–20860).
- `ORA_WLF_REST_SERVICE_ACCESS_ALL_LEARNING_ASSIGNMENT_PROFILES` (3586–3606)
  -> `WLF_REST_SERVICE_ACCESS_LEARNING_ASSIGNMENT_PROFILES_PRIV` (23701–23716)
  -> `RestAccessLearningAssignmentProfiles` invoke and REST create/update
  (21298–21316). Read-only variants do not qualify.

`common/model/src/oracle/apps/hcm/learn/common/model/events/assignments/profiles/api/LearningAssignmentProfilesSecurityUtil.java`,
lines 97–131, requires full REST access, or Manage Profiles plus View All Catalog
Items, or Manage Profiles plus View Catalog Items and a successful CAP check.
The lifecycle adapter supports the first two assessed branches: Specialist, the full REST
aggregate, or a management duty/aggregate paired with the All Items duty/View All
aggregate. It does not substitute parent readability for the third branch's CAP
check; custom/scoped roles require security-owner assessment.

Current public references corroborate the root role chain:
[Profiles REST security](https://docs.oracle.com/en/cloud/saas/human-resources/farws/Learning_Cloud__Learning_Assignment_Profiles.html)
and [Learning Specialist](https://docs.oracle.com/en/cloud/saas/human-resources/oawpm/Learning_Specialist_job_roles.html).
The latest readiness release checked on 13 November 2026 is 26D; these are
current unversioned guides. Child POST/PUT acceptance is not established by them.
