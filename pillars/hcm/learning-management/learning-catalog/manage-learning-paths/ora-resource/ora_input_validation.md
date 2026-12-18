# Learning Paths Input Validation

Sources: the current task behavior contract and current target `learningPaths`
Describe metadata.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request identity | target environment; requested operation; row identifier | Stop the affected row before preview | Supply one exact environment, operation, and row identity | All requests | |
| Editable Learning Path creation workbook | Path and section inputs; existing-item selection; In Section, After, completion and access-rule choices with exact option mappings | Prepare the workbook for the user before loader artifact preparation | Use the spreadsheet selection workflow below; do not create or edit a DAT file directly as the user input surface | User requests Learning Path creation | |
| Path definition | learningItemTitle (business title); ownership when applicable; visibility; lifecycle intent; validity and renewal values when supplied; existing technical identity for update | Return row-specific missing fields | Complete the minimum parent definition; new path numbers are server generated, not required caller input | Create or parent update | |
| New-path duplicate-title evidence | Exact proposed title in inputs.learning_path.learningItemTitle; complete current-target results; explicit duplicate_title_decision only when matches exist | Stop the affected creation before approval | Run the task-local duplicate-title resolver; show matches and select another title or explicitly create another; include the decision in ordinary exact-artifact approval | Every new Learning Path creation | resolve_learning_path_duplicate_title |
| Empty Draft intent | explicit emptyDraftRequested value | Require an explicit choice | Confirm whether an empty Draft is intended or provide a section/activity manifest | Create without sections or activities | |
| Section and activity manifest | Section status or confirmed supported default; section order and completion rule; resolved existing elearn reference; activity order, format, status, and section membership; distinct source-row identities | Stop only the affected path group | Correct the grouped manifest without asking for new section/activity numbers; numbers are server generated. Adding or replacing an activity links an existing Course, Self-Paced Item or Event and still requires authoritative eligibility evidence | Structure is supplied or activation is requested | |
| DAT parent and section linkage | Each section's binding to its path; each activity's binding to its section; distinct source-row identities and the registered generated-key linkage | Stop the affected grouped path before artifact preparation | Verify PathImportKey and PathSectionImportKey linkage in fresh published metadata and the generated template, retaining same-target deployed operation evidence; use only generated headers and keep new Fusion IDs/numbers blank. Unpublished registration metadata alone does not prove runtime correlation | A structured path is prepared for Data Loader | resolve_learning_path_loader_registration |
| Existing learning item for a section activity | Existing learning-item title as lookup-only input, requested Course/Self-Paced/Event type when known, or an exact supported learning-item ID/number reference; retain parent path, section and source-row identity | Stop only the unresolved activity row | Resolve a supplied title before the preview and immutable spreadsheet/loader artifact; retain the item type and verify add availability separately; never substitute a title for a technical activity reference | An existing learning item is added or replaces an activity and a title is supplied | resolve_learning_path_activity_title |
| Dependency graph | section and activity display predecessors; completion-access predecessors | Stop graph validation for the affected path | Supply exact predecessor references from the same grouped manifest | Any predecessor is requested | resolve_learning_path_existing_graph |
| Existing path identity | exact learningItemNumber, technical learningItemId, or title for search/disambiguation; technical identity and fingerprint required before execution | Accept a title at intake; block execution until technical identity resolves | Use Title Search Policy; if search is unsupported request an ID/number and report the missing contract | Explicit-number collision, non-create operation, or reconciliation | resolve_learning_path_identity |
| Extensible attributes | WLF_LEARNING_ITEM or WLF_LI_SPECIALIZATION context plus target-confirmed segments | Stop extensibility processing | Refresh target metadata and resolve every supplied segment and value | DFF values are supplied | |
| Approval evidence | immutable grouped manifest and preview fingerprint with fresh explicit approval | Stop before mutation | Refresh all applicable evidence and obtain approval for the exact valid rows | Any live mutation | |

## Existing-parent PATCH routing

Resolve the existing root by its exact `learningItemNumber` and confirm its
numeric identity and returned REST self link. The reviewed Learning Paths
resource uses the number in its item URL. For a registration with this contract,
the root URL override is `PatchUrl=/learningPaths/<learningItemNumber>`; preserve
the numeric `learningItemId` surrogate, its table/column and the natural-number
derivation query. Do not put a learning item number into the surrogate-ID field.

The override belongs only in the BO registration. Prepare an existing-parent
update from the fresh published template using `learningItemNumber`, the
requested writable fields, `RestAction=PATCH`, and `effectiveOf=RangeMode=UPDATE`
when current metadata supports that effective-date context. A title-only update
has one populated root row and no child rows or temporary import keys. Preserve
status, languages, section/activity identities and relationships on readback.
Do not reuse the create payload or substitute the UI's batch upsert action.

Saved registration, publication/Update Attributes and successful runtime load
are separate evidence. After a registration correction, refresh metadata and
the generated template through core.data-loader before preparing a new immutable
artifact. The public BO metadata may not expose PatchUrl; do not claim the URL
override is verified from template columns or Update Attributes success alone.
Use published Fusion metadata and retained same-target deployment evidence; disclose
unexposed URL details without requiring registration-portal inspection. Keep the existing Task Hook and exact-load
approval gates. Registration maintenance retains its separate Save/Publish gates.

If a PATCH returns Not Found, retain the exact object error and reconcile the
current object before another attempt. Compare the item self link and loader
URL/key configuration; an ID-versus-number mismatch is a diagnosis to verify,
not proof of the outgoing URL. Never invent keys or replay the same failed load.

## Add a section to an existing path

Normalize this operation as `create_section` with `execution_route=data_loader`,
the exact existing path number in `object_key` and `inputs.learning_path`, the
proposed title in `inputs.section.activitySectionTitle`, and selected items in
`inputs.activities`. The activity title resolver supports this operation as well
as new-path creation; do not relabel it as a new path to resolve items.

Read the complete current section/activity collections. Verify the path exists,
the proposed section title is absent, and each exact Course/Self-Paced/Event item is
available and not already associated with the path. If the title exists, resolve
that conflict instead of creating a duplicate. Validate the selected order,
completion and access settings against the current graph. For an all-required
section after Section1, require Section1 to exist and precede the new section,
use the validated previous-section access rule, and require every new activity
through the section's completion rule. Preserve other sections.

Complete `section_add_safety`, activity eligibility, graph, impact and registration
checks. Prepare sparse rows through the existing change-payload adapter and retain
them as `inputs.loader_rows`. Bind the final proof to the live `capture_fingerprint`
and call preflight with `captured_records`; `learning_path_section_add` requires
an empty root and only the exact new section and its activity POST rows, linked
to the selected existing path and resolved catalog items. No archive is required
before approval. Missing metadata or mismatched linkage remains a blocker.

For a verified all-items operator with complete current identity/roles and loader
metadata, missing child-create grant mapping is disclosed as assessed, never as
a verified grant. Explicit denials, supplied audits and incomplete evidence do
not fall back to this policy. Fusion enforces write permissions. Present that
limitation with the one final Data Loader approval; do not request a separate
waiver or workbook confirmation for already supplied choices.

Adding a section creates a child resource even when its path already exists.
Use a child `RestAction=POST` row, not PATCH of the deleted or new section and
not a new parent POST. Resolve the existing path number and use this section
collection override where the target uses number-addressed path URLs:

`PostUrl=/learningPaths/<learningItemNumber>/child/activitySections`

Keep the section's new ID/number server-generated and preserve its numeric
surrogate and parent-key derivations. The section PATCH/DELETE item override
does not control POST. Validate fresh published loader mapping and retained
same-target POST evidence before submission; a successful collection GET proves addressing only,
not POST authorization or runtime loader acceptance.

For a new section with an activity, independently validate generated-section
correlation through PathSectionImportKey and the activity POST route. Do not
assume the Activities PATCH override controls creation or that a section POST
correction alone establishes nested activity support. Preserve the existing
path and sibling structure, check current learner impact and activity selector
eligibility, then use the live Data Loader preview and approval. Read back the
new identities and both relationships after terminal success.

## Child update and delete registration

For number-addressed existing children, the reviewed loader uses the component's
`PatchUrl` for both PATCH and DELETE. It substitutes placeholders from that
row's staged attributes; it does not inherit the root override for a child-only
row. Preserve numeric surrogate mappings and use these item URL overrides:

| Component | PatchUrl |
|---|---|
| activitySections | /learningPaths/&lt;learningItemNumber&gt;/child/activitySections/&lt;activitySectionNumber&gt; |
| activities | /learningPaths/&lt;learningItemNumber&gt;/child/activitySections/&lt;activitySectionNumber&gt;/child/activities/&lt;activityNumber&gt; |

Activities needs an additional String `learningItemNumber` transport attribute
for the path ancestor. Include it in the DAT template, exclude it from the REST
payload, and leave Mandatory on Create off. It is neither the activity surrogate
nor its immediate-parent key; retain `activityId`, `activitySectionId`, their
number lookups and existing import keys. Do not add this field to an object or
parent user-key set merely to expose a URL placeholder. Keep the original key selection and verify the published metadata retains the
transport-only field without changing its key role.

For an existing-activity PATCH/DELETE row, resolve and supply all three exact
numbers from one verified path/section/activity lineage. Do not infer automatic
ancestor derivation or copy the referenced catalog item's number into
`activityNumber`. This transport-only field does not make a path number required
for nested creation, and these overrides do not change POST routing.

Before execution, verify the fresh published template exposes the custom field
and validate its mapping using published metadata and same-target deployment evidence.
Do not require saved registration JSON or a registration-portal session for routine execution. If the generator drops an unselected custom field, report that
registration gap rather than changing identity mappings to force inclusion.
Source-reviewed URL behavior and UI saves are not runtime acceptance evidence;
retain final Data Loader approval, monitoring and readback.

After a user reports publication and Update Attributes, refresh the target's
registered template and attribute mappings before reusing an earlier missing-field
finding. Record publication as user-reported unless independently verified.
Public metadata does not expose every URL/payload override: field presence alone
does not verify PatchUrl or ExcludeInPayload. Assess sections and activities
separately; an Activities ancestor-field gap does not by itself block a section-only
operation whose mapping and other gates pass. Do not replay a previous failed
load as part of metadata verification.

The Learning Path REST activity identifiers map to the activity's learning-item
row: `activityNumber` is `WLF_LEARNING_ITEMS_F.LEARNING_ITEM_NUMBER`, and
`activityId` is `WLF_LEARNING_ITEMS_F.LEARNING_ITEM_ID`. Source:
`LearnActivityLearningItemVO.xml:1652–1674`, with the table alias at line 238.
`WLF_LI_ACTIVITIES_F.ACTIVITY_ID` is a distinct internal identifier, not the
REST `activityId` used here. Preserve the learning-item surrogate derivation;
do not switch its table merely because the resource is named activities.

Resolve each selected component through its complete ancestry:
`learningPaths -> activitySections -> activities`. Validate effective-date
context and item addressing independently for the requested operation.

With REST Framework Version 9, inspect `@context.links`; a missing top-level
`links` array does not mean links were omitted. Accept top-level `links` when
that is the response's declared representation. Follow the parent's named
`activitySections` child collection, select the exact section number and ID,
then use that section's returned `self`/`canonical` item link. Follow its named
`activities` child link for the association snapshot. Require matching identities
and the configured Fusion origin; do not manufacture an item URL from numeric
IDs. This establishes the REST target, not the loader's outgoing URL or delete
authorization.

- Check the saved `Is Effective Date` setting and the fresh published template
  for each selected child. When the operation requires `effectiveOf`, confirm
  how the loader supplies it; do not add an unregistered column or assume the
  root's setting applies to its children.
- Preserve numeric `learningItemId`, `activitySectionId`, and `activityId`
  surrogate mappings, their natural-number lookups, and the request-scoped
  creation import keys. Compare the loader's resolved item URL with the exact
  returned REST item link. A blank PATCH override is not itself a defect.
- Learning Communities provides a comparison pattern: its reviewed root and
  catalog-item child use `learningItemNumber` as the surrogate and leave PATCH
  overrides blank. Paths uses numeric surrogate IDs; do not copy Community
  keys or assume the same automatic URL construction. The reviewed Path UI
  addresses sections and activities by their numbers.
- Change a child URL override only after the adapter contract or an attributable
  request trace establishes the mismatch and the exact correction is approved.
  Verify ancestor-key substitution as well as the child's item key. Do not
  assume a PATCH override controls DELETE routing.

Validate effective-date controls, current child template columns and declared
operation support independently from returned item URLs. Template columns and
GET links do not prove loader URL construction or successful deletion. Do not
infer current registration flags from prior executions.

## Dependency-Aware Validation

For course-reference activities, reviewed server code recognizes
`activitySubType=ORA_COURSE` with `elearnId` or `elearnNumber`; the number is
resolved to the referenced learning item. A title or invented sample number
is not that reference. This fact does not prove new-item eligibility,
relationship exclusivity, permissions or Data Loader component support.
The activity-title lookup supplies candidate existence and identity only; retain
`LPT-DEP-ACTIVITY` until required eligibility and relationship evidence is established.
See [source review](../references/source-review.md). The reviewed server
activitySubType is not an attribute in the current nested-activity Describe;
do not serialize that internal name or assume it aliases activityType or
activityFormat. Use only the current REST and registered component fields.

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A new or replaced activity lacks authoritative eligibility or relationship evidence | Blocked for that row | Preserve unaffected rows; obtain an approved catalog-item resolver before this activity mutation | |
| An existing activity learning item is supplied by title | Lookup required for that activity row | Use the activity-title lookup; unresolved, ambiguous or incomplete evidence prevents artifact preparation for that row | resolve_learning_path_activity_title |
| An existing item has resolved identity but is proposed for addition or replacement | Selection availability required | Verify availability for that exact identity; owner existence alone does not make the activity row ready | verify_learning_path_activity_selection |
| A dependency edge is dangling, self-referential, duplicated, or cyclic | Invalid | Correct the grouped graph and rebuild the preview | resolve_learning_path_existing_graph |
| An explicitly requested empty Draft has no sections or activities | Valid structure exception | Continue with parent Draft validation; activation remains blocked | |
| Activation has no complete section and activity structure | Invalid | Add and validate a non-empty structure before approval | |
| Existing graph, usage, path, or activity state changed after preview | Stale | Refresh evidence, rebuild the grouped manifest and preview, and obtain new approval | resolve_learning_path_existing_graph |
| A documented change request remains nonterminal | Pending | Poll only its processing status and process identifier within the timeout | resolve_learning_path_change_request |
| Activation or retirement is requested | Lookup required | Resolve an enabled status and a supported current-to-target transition | resolve_learning_path_lifecycle_values |
| Parent deletion is requested | Usage evidence required | Prove deletion safety from current where-used, metrics, assignments, and learner impact | resolve_learning_path_existing_graph |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Describe mandatory versus user input | A mandatory attribute is not automatically a required user-supplied field: learningItemId has a server default expression, while learningItemCreationDate and learningItemLastModifiedDate are read-only. Omit generated IDs unless the selected import contract explicitly needs them; never request or write server audit dates | Parent create or update | read_learning_path_describe |
| Parent field names, types and lengths | Use learningItemNumber (string, maximum 2000), learningItemTitle (string, maximum 250), learningItemType (string, maximum 32), learningItemStatus (string, maximum 30), and learningItemVisibility (string, maximum 32). Describe marks title optional; the existing business title requirement still applies. Validate every additional field against current metadata | Parent create or update | read_learning_path_describe |
| Create-only attributes | learningItemId and learningItemType are inCreate; activitySectionId, activitySectionNumber, activityId and activityNumber are also inCreate at their respective child paths. Do not serialize them as PATCH changes; distinguish a registered loader identity key from a changed value | Parent or child update | read_learning_path_describe |
| Child generated identities and hierarchy | The developer clarified on 2026-10-07 that new section/activity numbers are server generated. The dated Describe marks number attributes mandatory without declaring defaults; that does not establish caller-required input. Omit generated numbers on create through the confirmed loader contract, retain section status or a confirmed supported default, and verify returned identities. Preserve learningPaths -> activitySections -> activities ancestry | Sections or activities are supplied | resolve_learning_path_loader_registration |
| Read-only completion counts | activitySectionActivitiesRequired and activitySectionTotalActivities are read-only numbers. Use them for verification, never as request fields. A requested completion count remains business intent until mapped to a documented writable completion rule/requirement and registered component; do not assume the count is directly writable | Section completion values are supplied | read_learning_path_describe |
| Optional descriptive fields | learningItemObjective and learningItemIdealLearner are writable strings, maximum 500 each; validate supplied values and omit them when not requested | Parent create or update includes these values | read_learning_path_describe |
| Exact REST/component mapping | Validate every requested scalar payload against its full canonical Describe path and current registered template with catalog_component_contract.assess; never silently discard unmapped fields. Child rows require their own ancestry. Continue task-specific business checks after eligibility | A parent or child loader mutation is prepared | resolve_learning_path_loader_registration |
| Title-based activity intake and section binding | Keep title input as lookup-only intent; retain the selected technical learning-item reference in its original path and section. Use only template-confirmed fields and keep activity relationship identity separate from the referenced learning item | A spreadsheet or grouped manifest contains existing learning-item titles for activities | resolve_learning_path_activity_title |
| Supplied or resolved path number is unique | Check exact-number collisions when a number is explicitly supplied; omission on a server-numbered create is valid and does not require a pre-create number finder | Create with an explicit number | resolve_learning_path_identity |
| Rows for one path are grouped before validation | Reject cross-path section, activity, or predecessor references | Multi-row input | |
| Section and activity identities are unique within the grouped path | Reject duplicate or unowned entries | Structure is supplied | |
| Every predecessor target exists in the same approved manifest | Reject dangling references | Graph changes | |
| Display and completion-access graphs are acyclic | Reject direct and indirect cycles, including self-reference | Graph validation | |
| Validity, renewal, due, and reassignment values are internally compatible | Reject incomplete or incompatible combinations | Validity or renewal is configured | |
| Draft and activation are separate | Never treat create or update as implicit activation | Create, update, or activate | |
| Operation is supported | Permit create, update, status PATCH, parent/section/nested-activity delete, and section/nested-activity create or update; reject copy and user-facing upsert | Any mutation | |
| Approved row selection is unchanged | Invalidate approval when a row is corrected, excluded, added, removed, regrouped, or reordered | After preview | |
| Section completion count shape | A supplied count must be an integer, not boolean, and within 0..number of eligible activities | A section count is supplied |  |
| Section and activity requirement fields | Require explicit supported section completion rule, required/optional flags and deterministic display order in the proposed manifest | Structure is supplied |  |

## Draft to Active loader mapping

An explicit activation changes an existing Learning Path; it does not create a
new root or repeat the original structured create. Resolve exactly one current
path by its existing generated number and verify its ID, ORA_SPECIALIZATION
type and Draft status. Read the complete current sections, activities, graph,
content and learner-impact evidence through the declared workflow. A title
alone is not the mutation identity.

Use `../scripts/learning_path_activation_payload.py:prepare_row` with current
owner metadata and that snapshot. The helper requires the exact root
registration, UCM-generated template fields, natural number key and writable
REST PATCH attributes. It prepares the following sparse root row; obtain the
actual headers and their order from the freshly generated template:

| Generated field | Activation value | Role |
|---|---|---|
| learningItemNumber | Exact existing path number from identity resolution | Update identity, not an existing Course/Self-Paced/Event number |
| learningItemStatus | ORA_ACTIVE | Explicit requested lifecycle state |
| learningItemSupportedLanguages | Selected enabled language codes, for example en or en,fr | REST string; preserve existing value if no change requested, omit if existing value is null |
| effectiveOf | RangeMode=UPDATE | Loader update context corresponding to Effective-Of; not a Learning REST body attribute |
| RestAction | PATCH | Existing-root update control; not a Learning REST body attribute |

Keep the root ID, section/activity IDs/numbers and creation import keys out of
this sparse row. No section or activity rows are needed for status-only
activation. The UI-only learningItemSupportedLanguagesSet must not be
serialized. `en` is an English selection, not a mandatory default inferred from
the example. An explicit language selection must be checked against the current
target's supported language choices; do not erase other languages silently.
Null language preservation does not prove activation allows null: required
language/content checks may still block approval and request a selection.

The VBCS edit branch uses a root batch upsert with this update context. That
source observation does not select batch/upsert for the skill. The task uses
core.data-loader's registered update route and core template conversion. If the
fresh template lacks a required mapping or PATCH support cannot be established,
stop with a catalog mismatch. Do not invent headers, substitute a direct POST
or edit a DAT file. Only a separately validated listed lifecycle exception may
use a different route under its own approval contract.

Before preparing the immutable load, require fresh identity and metadata,
independent activation access, complete nonempty structure, cycle/completion
checks, supported Draft-to-Active transition, enabled ORA_ACTIVE, supported
language values, content readiness and a current assignment-impact decision.
`catalog_preflight.py` requires lifecycle, path_graph, content_readiness and
assignment_impact for activation even without scope flags. Their assisted
owner evaluations remain required; this payload helper does not generate
passing evidence. If learner reconciliation is needed, establish its supported
route first; LC-RECONCILE cannot be bypassed by approval. Validate the final
normalized workbook, immutable artifact and Task Hook before the single exact
core.data-loader approval.

The preparation result always has execution_approval_ready=false. If already
Active, return no activation rows and avoid replay. An additional language edit
on an Active path is a separate update. After an approved load, read back Active
status, the exact approved language selection, unchanged root identity and the
complete unchanged section/activity hierarchy. Never automatically replay an
uncertain PATCH. Local tests and the earlier template are not live activation
certification; fresh metadata and runtime verification remain necessary.

See [the activation preparation guidance](../references/source-review.md#activation-preparation)
for the packaged mapping, current-target checks and readback requirements.

## Learning Path creation spreadsheet selections

For a request to create a Learning Path, first provide an editable XLSX workbook
for the user to enter the path/sections and select activity options. Do not edit a DAT file directly. The DAT
mapping below describes the later core.data-loader conversion of validated
spreadsheet selections, not the user-facing authoring step.

When the user has already supplied or confirmed the creation details in chat,
populate the workbook from those inputs, share it for reference, and proceed
directly to validation and the Data Loader preview. Do not require the user to
return the unchanged workbook or approve its contents again. Ask only about
missing or ambiguous selections. Workbook preparation and validation are not
separate approval gates; retain the loader's exact-artifact approval, including
the separate activation load when activation follows verified Draft creation.

Use the routed project workspace and declared metadata/reference read steps.
Reuse core.data-loader for the registered template and the spreadsheet skill
for the editable selection workbook. Keep user-facing selection inputs distinct
from the exact registered loader component fields. A UI authoring workbook with
helper/option sheets or labels is not directly uploadable as a loader workbook;
resolve confirmed inputs or returned workbook selections into the core template using
only supported fields and literal values. Do not pass helper columns, formulas,
option labels or local row IDs into the loader converter as Fusion attributes.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Workbook structure | Provide path, sections and activities input sheets with instructions. Keep the parent/section/activity bindings and source-row identities explicit; leave server-generated numbers/IDs unfilled. Preserve the core template/attribute/key reference workbooks separately | A creation workbook is prepared | resolve_learning_path_loader_registration |
| Learning Item selection | Provide supported existing Course/Self-Paced/Event Item choices with unambiguous labels and retained ID/number/type evidence. Scope any offered list to confirmed results, disclose partial catalog lists, and allow separately resolved exact-title/ID intake rather than claiming an incomplete list is exhaustive | Activity selection is offered | resolve_learning_path_activity_title |
| In Section dropdown | Populate choices from the available sections for that path in the proposed workbook, plus verified current sections when applicable. Retain a unique section-row binding if section titles repeat | Activity section placement is selected | |
| After dropdown | Provide section-dependent choices from activity associations in the selected section, excluding the current activity. Disambiguate repeated learning-item titles using the association's source-row identity. Rebuild choices or revalidate stale choices after section/activity changes; an empty section offers no existing After activity | Activity display placement is selected | |
| Completion selection | Show Defined at Section Level for the source-supported completion intent and preserve the section completion settings. Retain activityCompletionRequirement=ORA_DEFINED_BY_SECTION only after registered field/value validation; do not invent extra completion choices | Activity completion intent is entered | resolve_learning_path_loader_registration |
| When Learner Can Access dropdown | Query learningLookupsLOV with lookupType=ORA_WLF_ACT_SEQUENCE_TYPE through the declared read step; offer returned meaning values and retain their exact lookupCode mapping. Use spreadsheet list validation against option ranges, not a free-text request for enum codes or a hardcoded guessed list | Access options are offered | resolve_learning_path_activity_access_values |
| User-facing activity columns | Keep the visible sheet focused on the learning item and its section, position, completion and access selections. Resolve existing item IDs/numbers during processing and keep validation helpers outside the user input sheet. Do not add permanent Specific access prerequisite, Existing item ID (optional), Existing item number (optional) or Input check columns | A creation workbook is prepared | |
| Conditional access prerequisite | Collect the specific prerequisite activity only after the user selects After completing specific activity; confirm target-supported scope and mapping at that point. Prior-activity access is evaluated against final display order. Keep the conditional access reference separate from positioning After | A completion-dependent access rule is selected | resolve_learning_path_loader_registration |
| Returned workbook validation | Recheck every dropdown value and parent/section binding after the user edits the workbook; resolve codes and association references, reject unsupported pasted values, and refresh target-bound evidence before preview. Materialize literal supported fields in the core template without carrying selector helper fields into DAT | The user returns spreadsheet selections | resolve_learning_path_loader_registration |
| Selection review and loader handoff | Present the chosen path structure, section/order, existing items, completion and access rules. Obtain the loader's exact-artifact approval at its declared gate; let core.data-loader generate the derived DAT through its converter. Any subsequent correction starts with the spreadsheet and regenerated preview/artifact, not a manual DAT patch | Validated spreadsheet selections proceed toward creation | |

### Spreadsheet Examples tab

Include a visible Examples tab in every editable Learning Path selection workbook.
Label it "Reference only — not imported" and link to it from Instructions.
Keep actual input sheets limited to the user's requested data; examples must
never become extra paths or activities in the load.

Arrange the tab into Path, Sections and Activities example tables using the
same user-facing column labels and order as the corresponding input sheets.
Use synthetic titles and local reference labels, not real tenant IDs, environment
URLs or invented Fusion numbers. Leave generated path/section/activity IDs and
numbers blank. Explain that existing learning-item titles must be replaced with
items available in the user's catalog and resolved before import. Local example
bindings are authoring references only and never serialized as Fusion keys.

Provide these two reference scenarios:

| Example | Path | Sections | Activities | Expected behavior |
|---|---|---|---|---|
| Either-order onboarding | Sample Onboarding, Draft | Getting Started, order 1, Anytime, All activities required | Sample Welcome and Sample Essentials, orders 1 and 2, Defined at Section Level, Anytime | Both required; either can be taken first |
| Sequential sections | Sample Manager Development, Draft | Foundations, order 1, Anytime; Practice, order 2, After completing previous section; both All activities required | Two distinct sample learning items in each section, orders 1 and 2 within each, Defined at Section Level, Anytime | Complete both Foundations activities before Practice becomes accessible; activities within each accessible section can be taken in either order |

Show each section and activity as its own row in the workbook example tables,
with clear path/section bindings. Use friendly access meanings; match selectable
labels to the verified target choices. If a scenario's section access code is not
yet target-confirmed, label it "Requires target validation" instead of presenting
it as a confirmed dropdown option. Do not use the activity lookup to certify
section choices. If completionWorkflowEnabled is exposed in the input workbook,
show an explicit N example only with its supported field mapping; otherwise
explain that its support must be validated before inclusion.

Add short instructions: copy the desired example rows into the matching input
sheets, replace sample titles and choices, retain consistent section bindings,
and remove unwanted input rows. Editing Examples alone does not request a load.
Validate copied rows like any other input; samples bypass no identity, lookup,
graph or approval gates. Explain display order versus access order beside the
sequential example, including that inserting a section changes what "previous"
means.

During loader preparation, construct the import workbook only from validated
input sheets and the registered core template. Explicitly exclude Examples,
Instructions and lookup/helper sheets; never submit the authoring workbook by
iterating every worksheet. Before approval, reconcile root/section/activity row
counts with the intended input rows so no sample rows enter the archive.

### Minimal loader columns

Build each populated component sheet from the union of fields needed by its
selected rows: requested values, documented defaults chosen for serialization,
operation controls, and required identity/parent/reference keys. Select their
exact names and relative order from the fresh core template. Preserve all
requested values and relationships; do not copy every template column into the
derived import merely because it appears in the sample. Keep the complete
sample and attribute/key workbooks separately as references.

An all-blank optional column is omitted when it carries no requested intent or
required loader meaning. Blank is not automatically an intentional clear: retain
an explicitly requested clear only with a confirmed serialization contract, or
block that field. Keep fields needed by any row in the component, including keys
and supported controls. Continue leaving new server-generated identities unset.

Validate the complete emitted header set, not only nonempty row values. Every
business header needs current component-specific writable mapping for the
selected operation; validate loader-only controls and correlation keys against
their separate registered contract. A blank cell does not exempt its header from
validation. Use core conversion and the live session's captured headers/rows;
never repair a generated DAT manually.

The [minimal-column preparation guidance](../references/source-review.md#minimal-loader-columns)
shows that template coverage alone may disagree with the import engine. Treat a
known runtime rejection as unresolved for that target/version even if the same
header remains in a refreshed template. Omit an unused optional field; if the
user requested it, block that field until its mapping is resolved. Do not rename
it to a similar REST field, silently discard the request, or maintain a universal
blacklist from one target's failure.

## New activity UI to DAT mapping

Preserve the displayed intent in spreadsheet/grouped intake and
resolve it into the registered activities component under its selected section.
UI labels are lookup/selection input; they are not DAT column names or keys.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Learning Item | Resolve the selected existing Course, Self-Paced Item or Event and populate elearnId. Preserve the selected activity association's identity separately from the referenced learning item | An activity is added or replaced | resolve_learning_path_activity_title |
| Positioning rule: In Section | Offer the path's available sections and resolve the selected section uniquely in the current/proposed graph. Bind the activity row to that section through the confirmed loader parent-key mapping; a displayed section title is not activitySectionId | Section placement is selected | resolve_learning_path_loader_registration |
| Positioning rule: After | Offer activities belonging to the selected section; resolve the selected activity association and retain an insert-after intent. Map its registered activity number to activityDisplayPredecessorNumber when supported, and produce a consistent final activityDisplayOrder. Never use its elearnId, elearnNumber or learning-item title as the predecessor key | A display predecessor is selected | resolve_learning_path_loader_registration |
| After selection consistency | Reject self-reference, ambiguous association titles, references outside the selected section and stale selections after a section change. An empty section has no selectable After activity. If no predecessor is selected, retain explicit placement intent and a valid deterministic order; do not invent a predecessor or assume the insertion default from this screen | Activity positioning is supplied | |
| Completion Rule: Activity Type displays Defined at Section Level | The prior source body represents this intent as activityCompletionRequirement=ORA_DEFINED_BY_SECTION. Validate the registered field/value and retain its section completion rules; do not serialize the UI label Activity Type as a new field or replace the referenced item's ORA_COURSE/ORA_ELEARNING type | Section-defined completion is requested | resolve_learning_path_loader_registration |
| Access rule: When Learner Can Access | Resolve the selected label/code with lookup type ORA_WLF_ACT_SEQUENCE_TYPE and populate activityCompletionAccessRequirement with its exact lookupCode. The screen labels alone do not establish the codes for specific/prior activity completion | An access rule is supplied or changed | resolve_learning_path_activity_access_values |
| Access rule: Anytime | Retain no completion-access predecessor edge. The earlier body supplied ORA_ACTIVITY_ANYTIME; verify it through the access lookup. On update, clearing an existing access predecessor requires confirmed null serialization; omission alone must not be represented as a successful clear | Anytime is selected | resolve_learning_path_activity_access_values |
| Access rule: After completing specific activity | Retain the specifically selected prerequisite activity association separately from the display After selection. Resolve its registered activity number into activityCompletionAccessPredecessorNumber only after confirming target scope, supported mapping and graph validity; the screenshot does not establish allowed cross-section references | Specific-activity access is selected | resolve_learning_path_loader_registration |
| Access rule: After completing prior activity | Resolve the prior activity from the final proposed display order and review how reorder/move operations affect access. Confirm whether the selected target uses the access code alone or also requires activityCompletionAccessPredecessorNumber; do not infer wire serialization or first-activity behavior from the label | Prior-activity access is selected | resolve_learning_path_loader_registration |
| Generated predecessor numbers | Keep proposed activity associations bound by source-row identity until the loader's generated-key/reference contract resolves their server numbers. Do not manufacture activityNumber values to populate display/access predecessor columns | A predecessor is newly created in the same artifact | resolve_learning_path_loader_registration |
| Separate positioning and access graphs | Validate both graphs for dangling/self/cyclic edges and completion feasibility. Selecting After changes positioning only; create an access prerequisite only when explicitly selected. Show section, final order, display predecessor, completion requirement, access option/code and access predecessor in the preview | Positioning or access rules are supplied or changed | |

The access lookup is a required read-evidence step for selected access values;
it does not resolve the generated section-key linkage or predecessor
serialization. Unconfirmed mappings block only their affected rows/fields.
Read existing graphs when needed and bind every reference to the immutable
proposed graph, including changes in section membership or display order.

## Nested browser payload to DAT population

The browser request describes one
parent with two activitySections and one activity in each section. Treat its
JSON body as source intent for Data Loader mapping. Its browser revision URL,
cookies, authorization, UI headers and upsert-mode header are not reusable
creation instructions and must not be copied into skill files or artifacts.
Create remains routed through core.data-loader; the supplied curl is not an
executor or proof of a successful loader operation.

Revalidate current canonical writable
fields, component ancestry, keys and selected operation through
resolve_learning_path_loader_registration before preparing an import artifact.
The older registration reconciliation also identified narrower sample headers;
do not substitute an older workbook or silently drop fields absent from the
current selected template.

Use one learningPaths row, two activitySections rows and two activities rows
for this source shape. Each component has its own METADATA header with exact
registered names, followed by its data rows; emit parent before sections and
sections before their activities. The nested JSON arrays become child rows,
not JSON strings in a parent cell. Preserve every source row's path and section
binding even when the child records are collected into one component block.

The table below groups all supplied scalar names by their owning component.
Populate only the fields selected by the approved design, with exact registered
column labels and writable-field validation. Unmapped requested fields block
the affected row; they are never silently discarded.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Parent definition and descriptions: learningItemTitle, learningItemFormat, learningItemShortDescription, learningItemLongDescription, learningItemIdealLearner, learningItemObjective, learningItemPublisher, learningItemCatalogProfileNumber, learningItemSupportedLanguages | Map to the learningPaths row using the same registered field names; retain the source path format ORA_LEARNING_PATH and validate supplied CAP/publisher/language references separately. Objective and ideal-learner values must also respect their current field limits | These parent fields are selected | resolve_learning_path_loader_registration |
| Publisher on creation | Apply [Publisher policy](../references/publisher.md): default omitted/blank values to ORA_LEARNING_DEPT; resolve explicit codes/meanings through current ORA_WLF_PUBLISHER. Invalid explicit selections produce a warning and default fallback without blocking creation. Serialize a code, never display text | Every creation, including direct requests and spreadsheets | resolve_learning_path_publisher |
| Parent lifecycle and visibility: learningItemStatus, learningItemVisibility, learningItemPublishStartDate, learningItemCommunityOverridesVisibility | Map to learningPaths; capture the source's Active intent for review, but serialize the selected lifecycle intent. A Draft-first create requires explicit ORA_DRAFT and does not inherit Active or implicitly activate. Serialize dates in the selected loader field's supported format | These parent fields are selected | resolve_learning_path_loader_registration |
| Parent effort and contributor fields: learningItemMaximumEffortInSeconds, learningItemMinimumEffortInSeconds, learningItemAuthorType, learningItemInstructorType | Map to learningPaths only when values are requested and supported. The supplied values are null; apply the null/omission gate below rather than copying a null string or populating sample defaults | These parent fields are selected | resolve_learning_path_loader_registration |
| Parent completion and conversation fields: raiseCompletionSignal, badgeAwardPolicy, learningItemCompletionCertificateEnabled, learningItemConversationOverride, learningItemConversationOnCatalog, learningItemLearnerDataCollectionTypeESS, learningItemLearnerDataQuestionnaireCodeESS | Map to learningPaths using supported values; retain the requested Y/N and enum choices. Null signal/badge/conversation/questionnaire values remain subject to the null gate; enabled features require their applicable reference/readiness checks | These parent fields are selected | resolve_learning_path_loader_registration |
| Parent enrollment and withdrawal fields: learningItemEnrollmentVisibilityMSS, learningItemAutoAssign, learningItemMarkCompleteMSS, learningItemApprovalRuleMSS, learningItemApprovalRuleESS, learningItemEnrollCondition, learningItemEnrollmentStartDate, learningItemEnrollmentEndDate, learningItemWithdrawalRuleESS, learningItemWithdrawalRuleMSS | Map to learningPaths, preserving each ESS/MSS field separately; do not interchange them. Validate combined enrollment dates and supported codes; absent dates do not authorize invented date values | These parent fields are selected | resolve_learning_path_loader_registration |
| Parent validity and renewal fields: assignmentEnableRenewals, assignmentValidityPeriodBeginRule, assignmentValidityPeriodExpiryRule | Map to learningPaths as one coherent validity/renewal design. The supplied N, ORA_AFT_COMP and ORA_EXP_NEVER values are source examples, not global defaults | These parent fields are selected | resolve_learning_path_loader_registration |
| Section definition: activitySectionTitle, isVisibleInSelfService, activitySectionDisplayOrder | Map each activitySections object to its own row. Preserve titles exactly, including spaces; the two section display orders are 1 and 2. Retain its source binding to the parent path; populate the registered parent reference only through confirmed generated-key resolution | Sections are supplied | resolve_learning_path_loader_registration |
| Section completion and access: activitySectionCompletionRule, activitySectionCompletionRequirement, activitySectionCompletionAccessRequirement, activitySectionInitialLAStatusOverride | Map to the corresponding activitySections row. The source ORA_COMPLETION_SECTION, ALL, ORA_SECTION_ANYTIME and ORA_ASSN_REC_ACTIVE express completion/access intent; activitySectionInitialLAStatusOverride is not activitySectionStatus. Never replace them with read-only activity counts | These section fields are selected | resolve_learning_path_loader_registration |
| Section predecessor references: activitySectionDisplayPredecessorNumber, activitySectionCompletionAccessPredecessorNumber | Map non-null values to the owning activitySections row after graph/reference validation. Both values in the earlier Anytime example are null, meaning no explicit reference. Null does not cancel an implicit ORA_SECTION_PREVIOUS dependency; preserve the selected access code and do not manufacture wire predecessor numbers | Section predecessor fields are supplied | resolve_learning_path_loader_registration |
| Activity existing-item reference: elearnId | Resolve an existing Course (ORA_COURSE), Self-Paced Item (ORA_ELEARNING) or Event (ORA_EVENT) and map its learningItemId to elearnId on the correct activities row. The referenced learning item is already present; this row creates its activity association. Keep elearnId separate from generated activityId, the new path's learningItemId and activitySectionId. A resolved elearnNumber may be used only when the current registered reference contract supports it | Existing learning items are used as activities | resolve_learning_path_loader_registration |
| Activity completion and order: activityCompletionAccessRequirement, activityCompletionRequirement, activityDisplayOrder | Map to activities; preserve ORA_ACTIVITY_ANYTIME and ORA_DEFINED_BY_SECTION only when supported. Order is scoped to the section: both activities may have display order 1 because they belong to different sections | These activity fields are selected | resolve_learning_path_loader_registration |
| Activity predecessor references: activityCompletionAccessPredecessorNumber, activityDisplayPredecessorNumber | Map non-null values to the correct activities row after graph validation. Null values express no proposed predecessor edge; never manufacture an edge between activities merely because their sections are ordered | Activity predecessor fields are supplied | resolve_learning_path_loader_registration |
| Null versus omitted input | Preserve the distinction between an unspecified value, an intentional null and an explicit value. On create, omit an optional null only when the agreed design permits the server default/no supplied value. An intentional clear needs confirmed loader null serialization; otherwise stop that field. Do not serialize literal null, None or an invented null token | Any source value is null | resolve_learning_path_loader_registration |
| DAT serialization and loader control | Use the core converter and exact registered headers. For a supported create, MERGE is the DAT record directive and RestAction=POST is the loader-internal control, not permission to call the supplied browser POST. Validate text/dates/numbers and reject unsupported pipes or line breaks rather than corrupting pipe-delimited DAT records | A create artifact is prepared | resolve_learning_path_loader_registration |

### Completion workflow field

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Parent completionWorkflowEnabled | Map the explicitly supplied value to the root learningPaths row only after canonical Describe and current loader metadata confirm the writable field and selected value. The supplied UI example uses N; it is not a default or proof of loader support. Preserve omission versus explicit N versus intentional null. Do not silently discard, rename, coerce to boolean, or substitute learningItemCompletionCertificateEnabled | completionWorkflowEnabled is supplied | resolve_learning_path_loader_registration |
| Section access and order fields | Preserve activitySectionCompletionAccessRequirement independently of activitySectionDisplayOrder and both predecessor-number fields. The supplied UI example uses ORA_SECTION_PREVIOUS with null explicit predecessors; confirm the section field's target-supported value and loader null/omission contract. ORA_WLF_ACT_SEQUENCE_TYPE confirms activity options only, not section codes | Section access is supplied | resolve_learning_path_loader_registration |
| Deterministic sibling order | Require distinct positive integer display orders for sections within a path and activities within each section. Reject missing or duplicate positions in the final proposed manifest; do not resolve ties using input-array order. Do not require global activity numbering or contiguous positions without target evidence | Ordered structure is supplied | |

After a successful load, read back an explicitly supplied completionWorkflowEnabled
and compare it with the approved value. An absent/unreadable field is unverified,
not a confirmed N. Do not report full requested-field verification in that case.
Unsupported field/value/serialization evidence blocks that requested field before
approval; no direct REST fallback is added by this mapping.

### Server-generated identities and existing-item references

learningItemNumber,
activitySectionNumber and activityNumber are server generated for this create
flow. Their omission is valid intake, not a missing-input error. Do not ask the
user to provide them or populate synthetic sample numbers. The dated Describe's
mandatory flags and inputRequired=true on all three numbers conflict with VBCS
create code that permits their omission. Record that discrepancy and confirm
the intended server-generation behavior from create code and authoritative
source clarification before proposing a registration correction; do not
request fabricated caller numbers. The user confirmed server-generated numbers
and explicitly approved their Mandatory on Create correction. This approval
does not certify runtime behavior. The three ID attributes declare default expressions.
Omit generated identity values according to the
confirmed loader serialization contract and capture returned numbers/IDs during
readback. New learningItemId, activitySectionId and activityId are also not
values to invent or copy from sample rows. Section status remains a separate
configuration field: for new specialization sections serialize
`activitySectionStatus=ORA_ACTIVE` using the
[source-backed mapping](../references/section-status-source.md), after checking
current `ORA_WLF_LI_STATUS` membership, enabled flag and active dates. This applies
to new-path sections and sections added to an existing path. Do not copy parent
`ORA_DRAFT` into this field or confuse it with `activitySectionInitialLAStatusOverride`.
Preserve existing-section status unless a supported lifecycle change is requested.

The activity references an existing Course (ORA_COURSE), Self-Paced Item
(ORA_ELEARNING) or Event (ORA_EVENT). Resolve that item's existing learningItemId and populate
elearnId in the activity row under its intended section; retain the item's
existing number as lookup evidence or a supported elearnNumber reference.
This mapping does not create a Course, Self-Paced Item or Event. Source-row identifiers
may preserve grouping in the manifest but are not generated Fusion numbers or
DAT key columns.

The current registration declares two parent-key
relationships. On activitySections, learningItemId is an
ORA_PARENT_SURROGATE_KEY with AttributeMapKeyReferenceType=PARENT and
UserKeyAttrNames=learningItemNumber. On activities, activitySectionId has the
same parent-key classification with UserKeyAttrNames=activitySectionNumber.
The corresponding number columns are ORA_FOREIGN_KEY with reference type
FOREIGN_USER_KEY_EXCLUDE. Thus number-based parent references are explicitly
declared, beyond their presence in the template. Revalidate these mappings on
the selected target; the earlier assertion that no section-number alternative
was declared does not describe this current registration.

The browser payload binds an activity to its section by containment in that
section's activities array. Its elearnId refers to the existing learning item,
not to the section. Flattened loader rows must preserve the same grouping
through the registered parent references. Do not add ParentIdentifier or
SourceRef columns absent from the selected registration as linkage helpers.

When server-generated numbering is retained, learningItemNumber and
activitySectionNumber remain omitted. Their declared user-key role does not
make them temporary import aliases. Do not place source-row labels in those
columns or supply invented numeric surrogate IDs. The earlier published target
metadata reported IntKeySupported=No and no SourceSystemId/SourceSystemOwner
columns. Those generic integration-key findings do not rule out custom
ObjectUserKeys/ParentUserKeys in an unpublished registration.

For the standard business workbook creation route, validate the current public
learningPaths template, registered ORA_USER_KEY import-key columns, direct component
ancestry, supported actions and actual fields. The Learning adapter prepares
canonical rows; Core validates SourceSections and retains those rows until exact
approval. Fusion's registered loader resolves server-side URLs and key queries.
Do not require a second private PostUrl/ObjectUserKeys/SQL evidence provider in the
client workflow. Never edit registration as part of routine creation or invent
business numbers/surrogate IDs. Report actual loader/linkage failures and verify
the generated hierarchy after a successful load.

The following surrogate mapping notes are registration-owner reference material,
not a prerequisite for users to supply private runtime SQL:

Preserve the surrogate mappings below and the natural
user keys learningItemNumber, activitySectionNumber and activityNumber with
their existing derivation queries. Preserve the import-key no-row queries,
including their key-bind checks; never replace them with WLF_LEARNING_ITEMS_F
queries. These import values exist only within the request.

| Component | Surrogate attribute | Table and column to preserve |
|---|---|---|
| learningPaths | learningItemId | WLF_LEARNING_ITEMS_F.LEARNING_ITEM_ID |
| activitySections | activitySectionId | WLF_LEARNING_ITEMS_F.LEARNING_ITEM_ID |
| activities | activityId | WLF_LEARNING_ITEMS_F.LEARNING_ITEM_ID |

Routine loads do not modify registration. If published fields, key roles or
operation mappings conflict with the requested load, report the exact mismatch
for the registration owner. Refresh published metadata after a correction and
validate a new preview; registration changes do not authorize a load.

Validate generated identity handling for learningItemId, learningItemNumber,
activitySectionId, activitySectionNumber, activityId and activityNumber through
current metadata and post-load readback. A successful hierarchy readback does
not prove temporary-key exclusion from the outbound REST payload; validate
that exclusion independently.

For a new path and new sections in the same load, the loader must resolve or
propagate the generated parent identities to the correct child rows. The
declared ID/number alternatives link existing or resolved parents. The saved
temporary key sets establish the intended request-scoped correlation model;
configuration alone does not establish its published template or runtime
behavior. For a new or changed registration, retrieve fresh core.data-loader metadata
with REST-Framework-Version: 9 and the current template after the registration
owner's publication and attribute refresh. Do not reuse stale templates or invent
DAT headers. Validate all three components and both temporary parent-key fields.
Use the core converter and exact-artifact approval for the requested load;
verify generated identities, complete hierarchy and temporary-key exclusion.

If keys are absent or correlation fails, capture exact metadata and object/row
errors, investigate whether explicit child PostUrl is required, and do not
invent IDs or retry an uncertain create. If same-submission correlation is
unsupported, propose staged path/section/activity creation with generated
identity readback between stages; execute it only through an approved declared
workflow. Preserve independent parent-only work. Do not substitute direct REST
creation or silently flatten activities to the root.

Report one of these outcomes with the supporting evidence:

- **Confirmed same-submission support:** load success, all generated IDs/numbers,
  both parent-child relations, complete REST hierarchy readback and exclusion of
  temporary keys from the actual Learning REST payload are established.
- **Registration configured but runtime unverified:** configuration is present
  but one or more acceptance checks remain unverified. State which checks passed
  and which remain; hierarchy verification and payload exclusion are separate checks.
- **Same-submission unsupported; staged load required:** authoritative runtime
  errors or adapter behavior establish unsupported correlation. Propose the
  separately approved staged fallback; never infer this from a missing key alone.
- **Blocked by missing publication, metadata, or target access:** identify the
  missing prerequisite and its next action; do not invent headers or IDs.

The final preview must show one parent, both ordered sections, the correct
existing-item reference under each section, and each activity's completion,
access and predecessor rules. After the approved Data Loader operation, verify
the same nested structure and references through the existing results/readback
workflow; parent success alone does not establish child success.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LPT.VALIDATE_INPUT | decision | 1 | validate_input | valid->LPT.CHECK_DEPENDENCIES;invalid->LPT.HANDLE_ERROR | none | stop | One or more Learning Paths rows are normalized |
| LPT.EVALUATE_RESULT | decision | 7 | evaluate_result | verified->LPT.RETURN_SUCCESS;issues->LPT.HANDLE_ERROR | LPT.EXECUTION_GATE | stop | Validation or mutation evidence is reconciled with the approved rows, manifest, and preview |

## Interactive creation final validation

Use [the captured-record contract](../references/interactive-final-validation.md)
after core conversion and before Task Hook preview. Validate the live session
records, including selected root POST/title and complete bulk group coverage.
Retired archive facts and saved preflight envelopes are not an execution gate
for this route. Preserve all existing graph, dependency and access checks.

## Complete creation scope before submission

For multi-section creation with audiences in one payload, apply
[the complete-DAT contract](../references/single-dat-creation.md) before preparing
any partial load. Run the schema coverage precheck, validate section rules and
verify the audience component with the registration owner. Missing audience
registration blocks the requested complete load; do not silently split it.

## Standalone Learning Path audience load

For audience-only rows use the published learningItemAudiences BO, not the
multi-section creation validator. Require a verified existing Private
ORA_SPECIALIZATION parent, resolved Persons and User Groups and RestAction POST. Validate
current standalone schema with learning_path_audience.validate_loader_schema;
resolve selected scalar fields with catalog_component_contract for the exact
learningItemAudiences path. No section rows are required. Use the audience
reference for dependent visibility/create loads and generated key handling.

## Explicitly supplied parent number

Use [supplied parent-number linkage](../references/explicit-parent-number.md)
for structured creation with an explicitly requested `learningItemNumber`.
Propagate the root number to each section as a qualified excluded parent
reference; preserve the existing surrogate and import keys. Generated-number
creation continues to omit this reference.
