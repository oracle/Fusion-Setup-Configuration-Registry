# Performance Templates Input Validation

Execution policy: [FSM writes and read-only REST](ora_rest_execution.md).
REST names and metadata below describe reference/read projections; they do not
authorize resource writes. Apply creation/update rules to the validated FSM
archive and use the owning setup task for related-resource imports.

Sources: [REST resource and field guidance](../../performance-template-rest-source-contract.md). Verify UI-only behavior for the target release, validate read requests against live metadata, and validate writes against the exported FSM schema.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Root template create | Template name, document type, effective dates, set defaults, and required fields and references in the exported FSM schema. A process flow is required when periods exist, rather than for every incomplete definition. Resolve status and other business dependencies for the requested lifecycle. | Reject missing required fields or violated conditional requirements | Materialize the root row and complete parent/child graph, including SetId and SetCode defaults, then run the FSM archive validators | Create a template | inspect_template_rest_metadata |
| Root or child update | Unambiguous existing identity and the complete effective FSM record graph | Validate the effective state formed from the fresh record and proposed changes; do not prepare a partial REST payload | Read current values, preserve unchanged fields and required lineage, distinguish an explicit clear from an unchanged value, and validate the final archive before preview | Change an existing template or child | read_template_by_id |
| Template roles | At least one template-role record | Reject the new template or FSM import | Add one or more valid template roles before validation or import | A new template definition or FSM package is created | resolve_performance_role |
| New role on an existing template | Exact role identity and every section in which it participates | Stop before mutation when section membership is missing; reject a duplicate role or role action | Resolve the role and section choices, then materialize the complete role and role-action graph through the validated FSM archive workflow. Separate REST child creates are not a valid atomic route because the role action requires the generated `TmplRoleId`. | A role absent from the existing template is added | resolve_template_role_action_context |
| Remove an existing role and its last section action | Exact template and child identities plus current dependency state | REST deletion and atomic batches are disabled; FSM omission is not deletion | Record an unsupported-effect blocker; require a separately supported non-REST deletion workflow | A role and its final section membership are removed together | read_template_by_id |
| Child operations | Parent template identity and the supported FSM child columns for alerts, eligibility profiles at template or period level, periods, roles, sections, section items, questionnaires, due dates, period document types, or role actions | Reject a child absent from the supported FSM schema; deletion requires a separately supported non-REST workflow | Read existing children through the owning accessor, then materialize the complete FSM parent/child lineage and apply the generated-ID rules below | A child row is created, changed, or deleted | read_template_by_id |
| Template alerts | Fresh parent `TemplateTypeCode` plus a process-flow task supported by a non-Anytime template | Reject an alert create or update for `ORA_ANYTIME`; do not attempt a REST cleanup delete | Explain that template alerts aren't available for Anytime templates; do not preview, dispatch, or claim a saved reminder | An alert is created, changed, or deleted | read_template_by_id |
| Template period | Optional child record. When supplied: CustomaryName, ShortName, ReviewPeriodId, NominalFromDate, and NominalToDate | Do not require or create a period when it is absent; reject an incomplete supplied period | Provide names within their maximum lengths, a valid review period, and dates within template and review-period ranges | A period is created or changed | read_template_by_id |
| Period eligibility profile | TalentObjectType=`TEMPLATE_PERIOD`, TalentObjectId equal to the owning period identity, a resolved EligibilityProfileId, RequiredFlag, and ColumnValue equal to the owning period's exact ShortName | Reject a missing, null, stale, or guessed ColumnValue; do not copy a null source projection into a create payload | Read the fresh owning period and set ColumnValue from its exact ShortName before preview; verify the saved association under that same period | A period eligibility profile is included in the FSM archive | read_template_by_id |
| Period questionnaire | TmplRoleId, QuestionnaireId, and SectionId | Reject a new incomplete questionnaire row; validate an update against its effective existing state | Resolve the selected role to its template-role row, not the standalone performance-role ID; resolve SectionId to the selected template questionnaire section | A questionnaire is included in the FSM archive | read_template_by_id |
| Template section and role actions | A section definition and at least one template-role-action record for every template-section record; each role action is keyed by a user role already present in template roles | Reject the section operation | Add a valid action for each section and use only a role present in the template-role set | A template section is created or changed, including FSM import | resolve_template_role_action_context |
| Questionnaire section ownership | The fresh Worker `TmplRoleId` and every template role that will own a period questionnaire association | Reject a Questionnaire section without Worker access, or a period questionnaire whose role lacks access to that section | Bind `questionnaire_worker_tmpl_role_id` from the fresh template-role read; include Worker plus each questionnaire owner as section role actions, materialize every period questionnaire association in the same validated FSM graph | A `QUESTIONNAIRE` template section is created | resolve_template_role_action_context |
| Template section | Existing Section Definition and only supported section overrides | Reject the section operation | Select a Section Definition eligible under resolve_template_section, inherit its attributes, then apply valid dependent overrides | A template section is created or changed | resolve_template_section |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| DateFrom and DateTo are supplied | DateTo must be on or after DateFrom | Correct the date range before processing | |
| A template or child update is requested | Only columns and identity values supported by the exported FSM schema may be materialized; do not copy REST display, lifecycle, or ESS projections into the archive | Preserve required FSM identities and parent references and apply the generated-ID rules below | inspect_template_rest_metadata |
| A period is supplied | Period dates must be inside the template and review-period date ranges; a nonblank DueDate must be on or after the period start and isn't allowed for ORA_ANYTIME. A blank DueDate is valid in a task row, including for ORA_ANYTIME. | Correct invalid date values without dropping valid blank-date task rows | read_template_by_id |
| A period eligibility profile is supplied | `ColumnValue` must exactly equal the fresh owning period `ShortName`; a null value returned by a source/read projection is not a valid create value | Re-read the owning period and rebuild the immutable payload with its exact ShortName before preview | read_template_by_id |
| Ratings, calculations, or weights are supplied | Rating models, levels, calculation fields, and weight/minimum relationships must be compatible with the parent section settings | Correct incompatible or stale dependent fields | read_template_by_id |
| A delete is requested | Root DELETE is disabled; in-use or document-locked objects can't be deleted | Stop with an unsupported-effect blocker; neither REST deletion nor omission from an FSM archive is an allowed deletion route | read_template_by_id |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name and comments length | Name is required and has maximum 240 characters; Comments maximum is 4000 characters | Root template create or change | |
| Period names | `CustomaryName` is required, globally unique across performance-template periods, and has maximum 240 characters; `ShortName` is required with maximum 10 characters. Preflight the proposed customary name across templates. When the requested wording describes the period rather than requiring an exact literal name and that name is already owned elsewhere, derive a template-qualified unique name and report the actual name used; ask only when the user explicitly requires the occupied literal name. | Period create, update, or copy | read_template_by_id |
| Boolean and lookup-code fields | Translate REST read booleans and clear conversational yes/no values into the exported FSM column domain, including Y/N where required. Resolve coded fields against the applicable lookup/accessor domain. | Any flag or coded field is supplied | inspect_template_rest_metadata |
| General/Process numeric values | Require finite numbers. Populated participant minimums must be at least 0 and maximums at least 1; maximum must not be less than minimum. MinimumLengthComments must be at least 1 and MaximumLengthComments must not be less than it. StandardAlertDays must be at least CriticalAlertDays, including equality. Blank optional values stay blank. Normalize explicit total-maximum 0 to null under the defaulting rules before archive validation. | Relevant fields change; validate populated values again in the final CSV archive | |
| Participant limits | Enforce documented total and per-role minimum/maximum cross-checks and parent-flag dependencies | Participant counts or flags are supplied | read_template_by_id |
| Role-action user role | For FSM CSV, require the keyed user role to exist in template roles and require `UserRoleTypeCode` to be exactly `WORKER`, `MANAGER`, or `PARTICIPANT`. For read verification, resolve that role to `TmplRoleId` in the selected template; REST display fields do not replace FSM role keys. | A template role action is created or changed | resolve_performance_role |
| Section/item weights | Enforce 0 <= minimum <= weight <= 100 and at most two fractional digits where item weighting applies | A section or item weight is supplied | |
| Coordinated section weights | Resolve the complete effective set of included and excluded sections, require included section weights to total 100, and materialize every dependent calculation and manager-reason change in one validated FSM archive. Reject a sequence of independent REST section PATCH requests when two or more section weights or calculation memberships change, because Fusion validates the total after each request. | Two or more section weights or calculation memberships change together | read_template_by_id |
| FSM goal section type | Normalize the REST/export `SectionTypeCode` value `GOALS` to the FSM lookup code `GOAL` in `HRA_TEMPLATE_SECTION.csv`; do not copy `GOALS` unchanged into an import archive | A goal section is exported and regenerated for FSM import | resolve_section_type |
| Duplicate child rows | Reject duplicate period document types, period questionnaires, section role actions, content items, and scoped section sequences/names | Child create or update | read_template_by_id |
| Process-flow task rows | After dependency resolution and defaulting, verify the task coverage required by the FSM record graph: exactly one alert row per selected task when assigning/changing a flow, and exactly one due-date row per selected task for each new period. Require StepCode to match TaskCode; reject missing, duplicate, or foreign task codes within the owning template or period. Blank DueDate does not make a row incomplete. | Final FSM archive validation for process-flow assignment/change or document-period creation, subject to existing template-type and lifecycle guards | resolve_active_process_flow |
| Period document-type date domain | For every `ORA_HRA_TMPL_PERIOD_DOCUMENT_TYPE.csv` row, resolve the document type by its bare `Name` and require its bare `DateFrom` and `DateTo` to exactly equal the resolved document type effective dates. `HRA_TEMPLATE.DateFrom`, `HRA_TEMPLATE.DateTo`, `HRA_TMPL_PERIODS.TmplDefnDateFrom`, and `HRA_TMPL_PERIODS.TmplDefnDateTo` remain parent-template dates and must not be copied into the bare document-type date columns. | A template-period document type is included in an FSM archive | resolve_period_document_type |

| FSM CSV escaping | When creating or regenerating a CSV member, write headers and ordinary values without double quotes. Add double quotes only for an individual value containing a comma, double quote, carriage return, or line feed; double embedded quotes. Reject blanket-quoted CSV members. | FSM CSV import is prepared or revalidated | |

## Periods Preflight Input

Run scripts/validate_periods.py with operation, current, changes and context as
for the other tab preflights. Use REST read names, not guessed FSM headings.
Supplied periods and child collections contain complete membership for their
parent; existing rows may contain only their generated identity and a patch.
Omitted fields/collections remain unchanged; explicit null is a requested clear.
New rows omit generated IDs. Existing identities must belong to the current
parent. Deletion by omission remains unsupported. No network calls or writes
are performed by this preflight. Defaults are evaluated on a copy, not persisted.

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Current period state | Exact TemplateDefnId; complete periods with TmplPeriodId, changed current values and applicable DocumentExistsFlag; touched child collections with generated identities | Return needs_verification | Read the specific period and fully paginate the applicable graph; template DocumentExistsFlag or InUseFlag cannot replace period document evidence | Existing-period change | read_template_by_id |
| Permission | context.can_manage when verified, otherwise context.authenticated_access | Return needs_verification when neither is verified; block any known denial | Apply the authenticated-access policy below before any changed Periods operation | Periods preflight | |
| Review period | context.review_periods with exact ReviewPeriodId, StartDate and EndDate; effective template DateFrom and DateTo | Return needs_verification | Resolve through the existing unfiltered review-period lookup | Period creation or review/date changes, including parent date changes | resolve_review_period |
| Name uniqueness | context.period_name_matches object keyed by the exact proposed CustomaryName; each value a complete list/items envelope of matching CustomaryName, TmplPeriodId and TemplateDefnId | Return needs_verification; missing is not an empty search result | Use declared reads to verify the exact name across templates; exclude only this existing period | New period or customary-name change | read_template_by_id |
| Flow task evidence | context.process_flow matching effective ProcessFlowId with complete taskNames containing TaskCode | Return needs_verification | Resolve the selected flow; reject foreign/duplicate task codes and require full task coverage on new periods | Period creation, task changes or period date changes | resolve_active_process_flow |
| Questionnaire context | Effective sections and roleActions, template roles; context.questionnaires from the existing eligible questionnaire lookup | Return needs_verification | Bind the same-template role and Questionnaire section; for new graph rows use resolved RoleId and SectionDefId until generated identities exist | Questionnaire assignments change | resolve_questionnaire |
| Calibration context | context.process_flow.AllowShareLockForCalibFlag and context.profiles.ORA_HRA_COMP_CALIBRATION_STATUS_ENABLED | Return needs_verification | Read effective values; do not interpret omitted evidence as N | LockMgrShareForCalibFlag changes | resolve_template_feature_profiles |
| Eligibility initialization | Effective template eligibilityProfiles for omitted new-period eligibility; final period ShortName and complete retained associations for a short-name change | Return needs_verification | Preserve explicit collections and Required flags; apply documented owner defaults in the final graph | Period creation or short-name change | read_template_by_id |

Use child identities TmplPeriodDateId, TmplPeriodQstnrId,
TmplPeriodDocumentTypeId and TalentEligibilityProfileObjectId for existing rows.
Envelope hasMore=true or an unverified hasMore value requires pagination before
comparison. Partial expansions are never empty collections. Input is ephemeral;
retain only the prescribed redacted outcome, not raw template data.

Final CSV validation adds populated period-name lengths, date syntax/chronology,
template date bounds, due-date minimum/Anytime checks, period/child business-key
duplicates and final eligibility ColumnValue ownership. It cannot prove global
name uniqueness, lifecycle state, live reference eligibility or complete task
coverage without resolved evidence; keep the preflight and existing graph,
schema and reference validators. A blank task date remains a valid row.

## General/Process Preflight Input

The offline `scripts/validate_general_process.py` accepts JSON with:

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | operation=create or update | Reject malformed input | Supply the intended operation; deletion remains unsupported | Preflight | |
| Current state | current object; empty for create; exact TemplateDefnId and current values for every changed field on update | Return needs_verification | Use a fresh exact template read; fully paginate applicable periods, sections, section roleActions and roles | Update preflight | read_template_by_id |
| Requested changes | changes object using REST read names; omitted fields are unchanged and explicit null means clear; supplied child collections are complete replacements in the local comparison only | Reject malformed input | Normalize source-confirmed FSM names to read names for this local comparison; map back only through the fresh export schema | Preflight | |
| Resolved context | context.can_manage when verified, otherwise context.authenticated_access; context.profiles effective values; context.process_flow belonging to effective ProcessFlowId when needed | Return needs_verification for missing applicable evidence; block any known denial | Obtain access and dependency evidence through the existing workflow; apply the policy below, never invent a value or call an alternate client | Preflight | resolve_active_process_flow |

Children accept a list or a REST items envelope. hasMore=true blocks preflight;
finish pagination first. The input is ephemeral runtime data, not a tracked
fixture or project artifact. Retain only the prescribed redacted rule outcome.
The lifecycle rules and outcome handling belong to ora_design_enforcement.md;
numeric archive validation does not replace that stateful gate.

### Authenticated-access policy for all three preflights

When the selected workflow has verified manage permission, pass that evidence
as `context.can_manage`. No separate read-only manage-privilege endpoint is
declared here. Otherwise, pass `context.authenticated_access=true` only after
a fresh successful, compatible read through the declared template adapter in
the same target and authenticated session. Retain its target, time, status and
sanitized evidence reference. A failed, stale, mismatched or incompatible read
cannot supply this value. Never set `can_manage=true` from read success.

Missing access evidence remains `needs_verification`; an explicit denial in
either field blocks even when the other is true. With authenticated access and
unknown manage permission, local validation may continue and reports that
write authorization remains unverified. The existing Data Loader approval gate
still applies, and Fusion enforces write authorization on that approved
operation. Classify a denied write as auth/authz and do not retry it. This
policy applies to General/Process, Sections/Content and Periods; it grants no
new route and relaxes no lifecycle, dependency or data-validation rule.

## Sections/Content Preflight Input

Run scripts/validate_sections_content.py with the same operation, current,
changes and context envelope as General/Process, using REST read names. A
supplied sections, roleActions or items collection contains the complete
membership for its parent; existing rows may contain only their identity and
changed fields. Omitted fields and child collections are preserved. Omission
of an existing row is a deletion request, not an implicit FSM delete. Rows
with generated SectionId, TmplRoleActionId or ItemId must match the current
parent; new rows omit those IDs. Map back only through the exported FSM schema.

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Current parent and child state | Exact TemplateDefnId, applicable lifecycle fields, fully paginated sections and touched child collections; include all sibling types and sequences when structural uniqueness is evaluated | Return needs_verification | Read current state; an omitted collection is not an empty collection | Existing-template Sections/Content change | read_template_by_id |
| Section definition evidence | context.section_definitions collection with SectionId, SectionType, ReferenceSectionId, EvaluationTypeCode and applicable EnableSyncFlag | Return needs_verification | Resolve the selected definition, retain inherited fields and template sync context | New section or definition/type/reference change | resolve_template_section |
| Template role evidence | Effective roles collection and role-action TmplRoleId; for new graph rows use resolved standalone RoleId until Fusion generates TmplRoleId | Return needs_verification | Bind actions to exactly one effective template role without fabricating generated IDs | Role actions are supplied | resolve_template_role_action_context |
| Content reference evidence | context.content_items with ContentItemId and RatingModelId; context.rating_levels with RatingLevelId and RatingModelId when a target is affected | Return needs_verification | Resolve manual/profile selections through resolve_section_content_item. For Copy from Section, use resolve_section_definition_content and normalize each fresh source ProficiencyRatingModelId as context.content_items.RatingModelId. Verify target levels through resolve_rating_level; clear or reselect stale targets before rerunning preflight | Content item or model/target changes | resolve_template_references |
| Qualifier evidence | context.qualifiers with QualifierId and QualifierSetId from the applicable section-specific set | Return needs_verification | Use existing enhanced/legacy profile capability and qualifier lookup | A qualifier changes | resolve_role_action_qualifier |
| Operation intent | context.section_actions keyed by SectionId or new:index, values add_existing (default) or create_definition; context.content_actions keyed the same way, values manual (default), copy_section or copy_profile | Reject unknown action values | Carry the actual requested operation; new:index is the zero-based index in the supplied sections collection and is never an FSM identifier | Sections/Content preflight | |
| Numeric and duplicate child values | Populated section/item weights and minimums, section sequence numbers and child business identities | Reject invalid values | Retain existing weight bounds; validate finite nonnegative unique section sequences, item precision and duplicate child identities in the final CSV validator too | Section/item values or membership change | |

Resolved context is ephemeral evidence from the existing declared workflow,
not a new lookup or external-operation route. Lists and REST items envelopes
are accepted; hasMore=true or malformed collections cannot pass. Do not persist
the input or echo its payload. Retain the redacted rule result only. These checks
supplement the existing complete graph, copy-source, reference and final archive
validation; they do not replace it.

## FSM View Instance Names

For every populated row in `ORA_HRA_TMPL_PERIOD_QSTNR.csv`, write
`ViewInstanceName=TemplatePeriodQstnr`. Reject a missing, blank, or different
value, including `TemplatePeriodQstnrVO`, before archive approval. A header-only
member has no questionnaire row to validate.

The metadata XML node `TemplatePeriodQstnrVO` is not the CSV view instance
name. Preserve the exported XML unchanged; do not derive this CSV value from
`XmlNodePath`, or remove `VO` from other members' names by analogy. This mapping
was verified by a successful Performance Templates FSM import on Fusion
11.13.26.10.0.

For every populated row in `ORA_TMPL_PERIOD_ELIGIBILITY_PROFILE.csv`, write
`ViewInstanceName=TmplPeriodElgbltyProfileObj`. This value is confirmed by the
populated CSV export from the same Fusion release. Reject missing, blank, or
different values, including `TmplPeriodElgbltyProfileObjVO`. Keep the metadata
XML unchanged; its node name is not the CSV view instance name.

## Generated-ID Null Handling

An `...Id` column is a generated technical identifier, rather than a business
key, when it is blank in the exported create-source row and the corresponding
row is identified by a `GroupingKey` or parent-reference fields. For a new FSM
record, leave such columns empty. Do not write the literal string `#null`.

For a new `HRA_TEMPLATE_SECTION.csv` row, the following generated IDs must be
blank unless Fusion has already returned a real ID for an existing-row update:

- `ContentTypeId`
- `PerfRatingModelId`
- `ProfileId`
- `ProfileTypeId`
- `SectionDefId`

`#null` is not an empty value for this import contract. Fusion can treat it as
a supplied technical value, preventing the parent Template Section from being
materialized and leaving a dependent Template Role Action without a resolvable
`SectionId`. Reject the archive before approval when any of these five fields
contains `#null` for a new section row.

## FSM Grouping-Key Composition

For a new or regenerated Performance Templates FSM CSV row, derive
`GroupingKey` from the complete ordered business-key values below. Join values
with commas and format every date component as `YYYY-MM-DD`, even though the
corresponding CSV date field is formatted as `YYYY/MM/DD`. Do not trim,
shorten, reorder, or substitute a display value for a key component. Preserve
meaningful whitespace in an exported source value, and use ordinary CSV
escaping when a component itself contains a comma.

Use this notation in the table:

- `T` = `TemplateName,TemplateDateFrom,TemplateDateTo`
- `R` = `RoleTypeCode,RoleName,RoleDateFrom,RoleDateTo`
- `S` = `SectionDefnName,SectionDefnDescription,SectionDefnDateFrom,SectionDefnDateTo`

| CSV record | Required `GroupingKey` composition | Notes |
|---|---|---|
| `HRA_TEMPLATE.csv` | `T` | Use the template name and effective dates. |
| `HRA_TEMPLATE_TRANSLATION.csv` | `T` | The translation row uses the same root key. |
| `HRA_TEMPLATE_ROLE.csv` | `T,R` | The role's type, name, and effective dates are all required. |
| `HRA_TEMPLATE_SECTION.csv` | `T,S` | The section description and effective dates are key components; do not use only the section name. |
| `HRA_TEMPL_SEC_ITEMS.csv` | `T,S,CiName,CiContextName` | Use the content item's exact name and context. |
| `HRA_PROCESS_STEP_ALERTS.csv` | `T,StepCode` | The process step code identifies the alert row. |
| `HRA_TMPL_PERIODS.csv` | `CustomaryName` | The template-period customary name is the sole key. |
| `HRA_TMPL_PERIODS_TRANSLATION.csv` | `CustomaryName` | The translation row uses the same period key. |
| `HRA_TMPL_PERIOD_DATES.csv` | `CustomaryName,StepCode` | The process step code identifies the due-date row. |
| `ORA_TMPL_PERIOD_ELIGIBILITY_PROFILE.csv` | `CustomaryName,EligibilityProfileName` | Use the eligibility profile's resolved name. |
| `ORA_HRA_TMPL_PERIOD_QSTNR.csv` | `CustomaryName,UserRoleTypeCode,RoleName,RoleDateFrom,RoleDateTo` | The questionnaire name/code is not part of this grouping key. |
| `ORA_HRA_TEMPLATE_ROLE_ACTION.csv` | `T,R,S` | This is an 11-component key. Include the full section composite, especially description and effective dates. |
| `ORA_HRA_TMPL_PERIOD_DOCUMENT_TYPE.csv` | Leave `GroupingKey` blank | This entity is parent-resolved from its supplied template/period/document-type fields; never invent a grouping key. |

Reject an archive before approval when any populated `GroupingKey` does not
exactly match this composition. In particular, a shortened template-role-action
key cannot resolve its `SectionId` during import.

## Grouping-Key Derivation and Verification Gate

Do not copy a `GroupingKey` from an exported comparator. Populate every row's
business identity, effective dates, and parent-reference fields first; derive
its `GroupingKey` only as the final row transformation. Before archive approval,
reparse each generated CSV member, recompute every nonblank grouping key from
the applicable table above, and reject the archive when the supplied and
recomputed keys differ.

For `HRA_TEMPLATE.csv`, the exact computed key is:

```text
{Name},{DateFrom formatted YYYY-MM-DD},{DateTo formatted YYYY-MM-DD}
```

For example, a row with `Name=Vision 2027 Annual Performance Evaluation`,
`DateFrom=2027/01/01`, and `DateTo=2027/12/31` must use
`Vision 2027 Annual Performance Evaluation,2027-01-01,2027-12-31`; it must
not retain another template's name or dates. Treat a mismatch as a blocking
identity error, even if the CSV shape and Fusion Data Loader validation succeed.

## Pillar-Local FSM Archive Validation Gate

After the final Performance Templates FSM archive is built, and before its
Task Hook preview, approval, or `core.data-loader` submission, run:

```text
python pillars/hcm/performance-management/performance-template/performance-templates/scripts/validate_performance_templates_csv.py <final-fsm-archive.zip>
```

The validator may receive either the final ZIP or its extracted folder. It
recomputes documented `GroupingKey` values, verifies parent-member lineage and
parent-reference resolution within the archive, and rejects literal `#null`
values, invalid questionnaire view instance names, and section rating models
that violate the [section defaults](ora_defaulting_rules.md#template-section-defaults).
The Task Hook must also validate the process-flow task coverage above against
the resolved task set after defaults are materialized; the local CSV validator
has no process-flow task context and cannot establish that coverage. Verify
that preparing the archive did not discard existing alert or due-date rows
solely because alert days were not requested or a due date is blank.
A nonzero exit is an input-validation blocker: correct the reported
member and row, rebuild the archive, then run the command again on the rebuilt
archive. Do not continue to Task Hook, approval, or import with an archive that
has not passed this command. Any change after a passing run invalidates that
result and requires a new run.

## FSM Parent-Reference Rewrite Gate

When deriving a new template from an exported comparator, replace every
parent-reference column with the identity of the row's actual parent before
deriving `GroupingKey`. A copied comparator reference is never valid merely
because the child row's own `TmplDefnName` or grouping key was updated.

- For every child, make each `HRA_TEMPLATE.Name`, `HRA_TEMPLATE.DateFrom`, and
  `HRA_TEMPLATE.DateTo` column equal the `HRA_TEMPLATE.csv` parent row.
- For `ORA_HRA_TEMPLATE_ROLE_ACTION.csv`, make each
  `HRA_TEMPLATE_SECTION.TmplDefnName`, `TmplDefnDateFrom`, and
  `TmplDefnDateTo` equal its owning `HRA_TEMPLATE_SECTION.csv` row, as well as
  matching the section's full name, description, and effective dates.
- For every period child, including `ORA_HRA_TMPL_PERIOD_QSTNR.csv` and
  `ORA_TMPL_PERIOD_ELIGIBILITY_PROFILE.csv`, make all
  `HRA_TMPL_PERIODS.TmplDefn*` and `HRA_TMPL_PERIODS.CustomaryName` columns
  equal the owning `HRA_TMPL_PERIODS.csv` row.

- For every `HRA_TEMPLATE_TRANSLATION.csv` row, make
  `HRA_TEMPLATE.Name`, `HRA_TEMPLATE.DateFrom`, `HRA_TEMPLATE.DateTo`,
  `Name`, `TmplDefnName`, `TmplDefnDateFrom`, `TmplDefnDateTo`, and
  `GroupingKey` match the owning `HRA_TEMPLATE.csv` row. Do not retain a
  comparator name, date, or translated comment. If the selected Fusion create
  contract does not support copied translations, stop and obtain authoritative
  guidance before omitting or changing the translation member.

- For every `HRA_TEMPLATE_SECTION.csv` row, require at least one matching
  `ORA_HRA_TEMPLATE_ROLE_ACTION.csv` row. When the design requires Worker and
  Manager access, require one action for each role. Resolve comparator section
  names through an explicit source-to-target map; never assume an active
  section name equals the comparator name.

Before approval, parse every CSV member and verify that every populated
parent-reference tuple resolves to exactly one parent row in the same archive.
Reject the archive if any parent-reference value names the comparator, another
template, or another period. A matching child `GroupingKey` does not repair a
stale parent reference.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PT.VALIDATE_REST_INPUT | decision | 10 | validate_input | valid->PT.DESCRIBE_REST_CONTRACT;invalid->RETURN_ISSUES | none | stop | A Performance Templates setup request is evaluated; reject REST writes and route creation/updates to FSM |
