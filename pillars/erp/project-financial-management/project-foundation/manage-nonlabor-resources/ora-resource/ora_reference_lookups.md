# Reference Lookups

## Workflow invocation boundary

Resolver names identify assisted preparation instructions and evidence
contracts, not framework Python functions. Invoke authentication, REST, exports,
validation and imports only through each named owning workflow or Codex
directive. Do not import framework modules, call internal functions, or wrap
them as an alternative entry point.

Skill execution must not navigate Fusion UI, inspect browser controls or accept
acceptance-test observations as reference authority. A missing supported source
requires explicit business input or a precise evidence blocker.

The task-owned DFF reader has the dry-run CLI contract below. It checks acquired
evidence offline; it does not acquire that evidence. Core Data Loader owns the
live session, captured-source validation, preview, approval and submission.
Preparation runs through the declared owning workflows before local candidate
evaluation. The local rule graph consumes captured evidence only; it does not
repeat external requests during Data Loader evaluation.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Native business names | Preserve complete supplied resource, expenditure-type and organization names in the native cells; never substitute lookup IDs |
| Reference validity | Native FSM resolves names and validates Usage class, rate rules and organization eligibility. Declare any check not independently verified before import as unevaluated |
| Existing identity | Obtain complete current native task data through shared.setup-export.task-level-export; use find_nlr_baseline before defaulting or merging |
| Expenditure reference evidence | Use resolve_nlr_expenditure_reference through its owning workflows when required for omitted Equipment or when reference evidence is requested; returned IDs are evidence only |
| Omitted Equipment on a new resource | Use resolve_nlr_equipment_default from verified owning-task export evidence, or request an explicit Yes/No. Never infer from a label or use a constant N |
| Omitted resource start | Use scripts/resolve_from_date.py with the established workflow business IANA timezone and one captured aware instant per batch; explicitly serialize the calendar date. Missing context holds only requests needing this default; no host-local timezone, parent-start or prior-record substitution |
| Omitted new-assignment start | Use resolve_nlr_assignment_start after baseline identity resolution; resolve the captured business date independently of the parent start |
| Existing-key omissions | Preserve complete independently exported baseline values; do not apply create defaults |
| DFF omitted and unchanged | No new discovery; preserve opaque baseline cells on updates |
| DFF supplied | Use the read-only DFF service handoff or complete supplied verified configuration. A separate deployment receipt is not mandatory for preparation; preserve known deployment blockers and disclose unknown state |
| Evidence boundary | Keep business input, source workflow, target/task, exact matched reference, capture time, completeness, hash, resolved value and native ZIP mapping. Never reuse comparison records as preparation answers |

## Lookup Operations

These are preparation handoffs to existing public workflows, not calls to
framework implementation functions. The invoking workflow must select the
read-only operation and satisfy its target, authentication, privilege and
artifact checks. A failed read is not an empty result.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_nlr_expenditure_reference | New resource omits Equipment or the business request explicitly needs expenditure reference evidence | Exact expenditure-type business name, selected target and supplied or resolved resource dates | core.fusion-api.rest-api-client workflow: GET /fscmRestApi/resources/11.13.18.05/expenditureTypesLOV with onlyData=true and escaped exact-name q; GET its returned identity child ExpenditureTypeClassesLOV. For omitted Equipment also use shared.setup-export.task-level-export --data for PJF_MANAGE_EXPENDITURE_TYPES in Project Financial Management / Project Foundation | REST header identity/name/date fields, child ExpTypeClassCode and linkage dates, complete pagination; native PJF_PROJECT_EXPENDITURE_TYPE.csv exact name and CostRateFlag when present in inspected target headers; original receipts, task, target, time, scope and hash | Compare the exact business name after server filtering; require one distinct header identity. Follow all pages. Validate returned USG linkage/date evidence without claiming absent relationships prove global absence. Independently inspect the complete owning native export and exact parent row before deriving Equipment | Matched identity and reference evidence; original business name remains ExpenditureTypeName. Pass native rate evidence to resolve_nlr_equipment_default; REST IDs never enter the NLR ZIP | Ambiguous identities or conflicting evidence hold the affected request. Failed/incomplete REST is not absence. If the supported lookup or export cannot establish CostRateFlag, request explicit Equipment; explicit-input native flow remains available with reference checks disclosed as unevaluated |

The exposed REST lookup does not establish CostRateFlag. Inspect the actual
native export header and one exact parent match; do not invent a flag column,
reconstruct it from the type name, or use a previous record's classification.
Organization names remain resolved by native FSM. No public organization
eligibility REST contract is established here; do not invent one or interpret
an internal view/accessor as an API. A business-name-only request may still reach
native validation with explicit required values and disclosed unevaluated checks.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_nlr_resource_start | New resource omits start after independent baseline proves key absent; existing resource date resolution | Established workflow business IANA timezone plus one aware captured batch instant, explicit supplied date or independently acquired existing baseline | Invoke task-owned scripts/resolve_from_date.py; see canonical Business Start Date resolution in ora_defaulting_rules.md. No external calls, implicit host timezone, or UI reference data | Resource StartDateActive in YYYY-MM-DD plus supplied/defaulted/preserved provenance, timezone and instant where applicable | Missing/invalid timezone holds omitted-create default only; invalid supplied date or unknown baseline holds affected request. Never default an existing row to today |
| resolve_nlr_assignment_start | New assignment omits start after independent baseline proves its composite key absent; existing assignment date resolution | Exact NlrName and organization Name, established business IANA timezone, shared batch instant and independently acquired existing interval when applicable | Invoke scripts/resolve_from_date.py --batch-file with scope assignment and exact row_key; apply Business Start Date resolution in ora_defaulting_rules.md. No external calls or parent-date fallback | StartDateActive in PJF_NON_LABOR_RESOURCE_ORG.csv for the exact returned key, with supplied/defaulted/preserved provenance | Missing context or baseline blocks the affected request; invalid supplied or resolved interval rejects it. Never move dates to fit the parent |
| find_nlr_baseline | Host preparation of every live create, update, ensure or unqualified upsert, before defaults and merged-candidate evaluation | Complete native setup-data ZIP independently obtained through the selected task-level --data export; matching target/task, successful FileContent, artifact hash/time/scope; requested exact resource and optional organization names | Exactly one resource NlrName equality; include every translation row linked by NlrName and every organization row with that NlrName; organization identity is NlrName plus Name; validate native members/headers and distinct complete keys | New or existing identity, current resource columns, language/source-language rows, all organization columns and opaque DFF/context values, baseline provenance; overlay remains owned by defaulting rules | Incomplete/unreadable/mismatched export or duplicate matches block. No resource match blocks an update; complete unfiltered absence permits new-row defaults. Existing exact key rejects create-another intent; an unqualified existing upsert uses a preservation merge. A new organization key may be added to one matched parent |
| resolve_nlr_equipment_default | New resource omits Equipment after current baseline proves its key absent | Complete same-target PJF_MANAGE_EXPENDITURE_TYPES data export acquired through resolve_nlr_expenditure_reference, original receipt/hash/time/scope, inspected parent headers, exact requested expenditure-type name | In PJF_PROJECT_EXPENDITURE_TYPE.csv require one exact ExpenditureTypeName match and an actual CostRateFlag cell Y or N; require matching completed export provenance. No REST LOV flag inference | EquipmentResourceFlag equals the evidenced CostRateFlag; retain business name, source member/key/column, raw flag and output mapping | Missing header/row/flag or incomplete evidence requires explicit Yes/No; conflicting or multiple exact matches block. Explicit choices and existing-key omissions do not use this create resolver |
| resolve_nlr_dff | Requested resource or assignment DFF value before native candidate evaluation | Current same-target Foundation DFF export and complete value-set evidence, plus optional deployment-state evidence from the handoff; requested scope, business segment name/prompt and optional context; inspected NLR native headers | Run scripts/resolve_dff.py using the Offline DFF Resolver contract; select exact parent DFF code and both exported parent keys; resolve exact segment Name, Prompt, SegmentCode or SegmentIdentifier within scope/context; require enabled writable fields, checked compatible constraints and no known deployment blocker | Exact native member and row key, scoped segment/context/column/value mapping and provenance; global-only category blank on create, contextual category actual ContextCode; baseline preservation on update | Missing/incomplete/ambiguous mapping, a known undeployed/failed state or read-only field, unsupported storage or unverified restrictions blocks the whole affected resource candidate; never silently discard it |

These are local matches over original evidence acquired by the owning workflows,
not hidden external calls or new organization eligibility lookups. Baseline acquisition
remains in the task's preparation workflow through shared export. No external
call is hidden in a local Task Node or performed inside Data Loader rule
evaluation. A validator consumes the preparation result and validates captured
native rows; it must not reread session sources to rebuild the candidate.

## Read-only DFF Service Handoff

When requested DFF values need existing-field resolution, the preparation host
performs these owning-service operations before the local candidate rule plan:

1. Use shared.setup-export.task-level-export for populated setup data from
   PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS, exact task name Manage
   Project Foundation Descriptive Flexfields, Project Financial Management /
   Project Foundation. Recheck catalog and CSV eligibility through that service.
   A dedicated Foundation DFF pillar skill is not required by this standalone
   shared-export route. Do not substitute the PJC Costing task or invent export
   selectors. Store the original ZIP in the project's exports directory with
   target/task, completed FileContent observation, capture time and hash.
2. In FND_APP_DESCRIPTIVE_FLEXFIELD.csv select exact parent codes
   PJF_NONLAB_RES_DESC_FLEX for resources and PJF_NONLAB_RES_ORG_DESC_FLEX for
   assignments. Resolve ApplicationId from the same export. Filter every child
   by FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId and
   FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode. Read global segments
   from ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv; keep context
   definitions, context selector and ordinary context-sensitive segments separate
   in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv,
   ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv and
   ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv respectively. Join ordinary
   segments to the exact exported context key. Check actual headers first.
   For a customer context name/code, match ContextCode, ContextIdentifier or Name
   exactly within those same two parent keys. Require one enabled context and
   retain its actual ContextCode for AttributeCategory. If a code and name were
   both supplied they must resolve to the same context. Ambiguity or an absent
   context blocks that request; a global segment needs no context. Do not make
   the consultant supply an internal code when the business name resolves.
3. Inspect ColumnName, EnabledFlag, ReadOnlyFlag, RequiredFlag, ValueSetCode,
   defaults and applicable constraints. Use core.fusion-api.apps-common.value-sets
   and core.fusion-api.rest-api-client to GET the documented valueSets collection,
   exact returned identifier and required child values; follow complete pagination
   and enabled/effective checks. If definition restrictions are missing, use the
   same shared exporter for the catalog-resolved Foundation task
   ORA_PJF_MANAGE_VALUE_SETS, or block the affected request. A value-set code alone
   is not evidence of maximum length, type or membership. Character FORMAT and
   INDEPENDENT values require their actual constraints; dependent/table validation
   needs an established context-aware validator, never arbitrary SQL or guesses.
4. Preparation uses the current bound metadata and complete value constraints.
   A separate deployment receipt is not a prerequisite. Preserve any known
   deployment or validation failure; wait for active deployment to reach a stable
   state and refresh metadata. Do not create/deploy configuration to discover it.

### Optional deployment-state evidence

The existing owning descriptive-flexfields status workflow can read
/fscmUI/applcoreApi/latest/flexfields/metadata/getDeploymentState/{resolved_application_id}/DFF/{url_encoded_flexfield_code}
through core.fusion-api.rest-api-client under its documented authentication and
request contract. A response with no job/not submitted establishes no associated
request, not deployment success or failure. Without a separate receipt, retain
unknown state and continue otherwise valid preparation. This does not establish
saved-state acceptance or waive a known failure.

When optional evidence is supplied, bind environment, exact target, aware capture
time, source reference, application and scoped flexfield. source_type must name
owning_configuration_workflow or owning_status_workflow. A supplied metadata_sha256
must agree with the inspected export. Reject conflicting or malformed evidence;
never discard an inconvenient failure. Failed/undeployed/cancelled validation or
deployment states hold the affected request; running/pending/submitted states
hold until configuration is stable. Missing/no-job state stays unknown.
The local reader can mark verified only for an owning-configuration Deployed
receipt covering the current export with consistent successful states. That
flag checks captured evidence consistency, not external truth or saved data.

Complete supplied configuration remains a separately attributed assisted path;
do not relabel it as an independently acquired export or fabricate receipts.
Omitted unchanged DFF cells need no new discovery. Read-only acquisition uses
existing owning workflows; no configuration mutation is part of this task.

## Offline DFF Resolver

`scripts/resolve_dff.py` adapts the Expenditure Categories offline reader for
the two Nonlabor scopes. It consumes acquired evidence; it does not authenticate,
fetch configuration, write a ZIP or submit anything. Invoke with `--archive`,
`--receipt`, `--request` and mandatory `--dry-run`. Output is JSON; a blocked
result exits 2 and contains no partial prepared cells. Keep runtime inputs and
results in the owning project's allowed artifacts, never in tracked skill files.

The sanitized export receipt contains `environment`, exact `target` origin,
`task_code`, `process_id`, `process_completed`, `captured_at`, `sha256` and
`source_ref`. The reader verifies the complete thirteen-CSV Foundation contract,
native metadata, archive integrity and both parent keys. Export absence is not
proof of absent target configuration. The coordinator verifies coverage/exclusions
before diagnosing a missing setup and routes any configuration request separately.

Each request is a JSON object. When present, value_sets is a JSON object keyed
by value-set code, each evidence entry is an object, and definition is an object.
Malformed types are rejected with structured blocked JSON and exit code 2;
they are not coerced into valid evidence.

Each request supplies:

- `scope`: `resource` or `assignment`; `row_key`: exact `NlrName`, plus organization
  `Name` for assignment scope. Optional `flexfield_code` must agree with scope.
- `environment`, `target`, aware ISO `not_before`, current `native_headers`,
  `operation` (`create` or `update`) and a safe retained-business `request_ref`.
- `fields`: business `field` with literal nonempty `value` (default intent `set`),
  or explicit `intent: clear` without a value for an optional field on update.
  Optional `native_column` must agree with metadata, never override it.
- Optional `context`: exact business Name, ContextIdentifier or ContextCode.
  Optional `context_code`, when supplied too, must resolve to that same enabled
  context. Only the resolved ContextCode becomes AttributeCategory. To explicitly
  clear an optional context on update use `context: {"intent": "clear"}` with no
  context_code or other context properties. Empty strings/null are not clear
  intents. Omitted context preserves the baseline.
- Optional deployment evidence follows Optional deployment-state evidence above;
  its absence does not prevent otherwise valid preparation. Returned deployment_state
  separates unknown/reported state from evidence consistency and saved acceptance.
- value_sets is keyed by actual ValueSetCode. Each entry binds environment, target,
  capture time and source reference. definition contains ValueSetCode, ValueDataType
  VARCHAR2, canonical ValidationType and positive integer MaximumLength, plus the
  complete rule-bearing projection: ValueSubtype, UppercaseOnlyFlag, ZeroFillFlag,
  SecurityEnabledFlag, Precision, Scale, MinimumValue, MaximumValue,
  MinimumValueNumber, MaximumValueNumber, MinimumValueDate, MaximumValueDate,
  MinimumValueTimestamp and MaximumValueTimestamp. Preserve acquired JSON types
  and explicit null bounds; missing fields are unknown, never defaulted away.
- The reader checks character length and INDEPENDENT membership. INDEPENDENT
  additionally requires membership_complete true and a complete enabled/effective
  allowed_values list of exact strings. FORMAT has no invented membership list.
  Unsupported validation types remain held for a declared evaluator.
- constraint_evaluations is a list of rule-specific evidence records for configured
  properties not decided locally. Each record names constraint, exact observed_value
  and JSON type, exact requested value, definition_ref equal to the current
  value-set source_ref, the complete unchanged definition, authority source_ref,
  reason, applicability (applicable/not_applicable/unresolved) and result
  (passed/failed/not_applicable/unresolved). Duplicate/unbound evaluations or
  unresolved applicability hold the request; verified violations return invalid_value.
  The former applicable_rules_checked/validated_values blanket assertion cannot
  replace this projection or per-rule evidence.
- Explicitly unset optional bounds or disabled flags are recorded as not applicable.
  TEXT subtype preserves literal text; unknown subtype/flags remain held. As in the
  Expenditure Categories acquired-evidence contract, character minimum/maximum
  applicability uses the documented exact _VALIDATE_CHAR_MINMAX suffix prerequisite;
  FORMAT data security is not applicable for acquired null/empty/N flags. The reader
  preserves the actual metadata values and records public authority references in
  constraint_checks. Other configured rules require their exact source-backed
  applicability/comparison, never guessed numeric or lexical interpretation.
- On update, `baseline`: the exact row key and all sixteen native DFF cells,
  including known blanks. Unchanged cells are carried forward. With no requested
  fields/context, preserve opaque baseline cells without new DFF discovery;
  no-DFF creates return not_applicable. Known required-field blockers still apply
  in the owning candidate workflow.

The result binds `cells` and `mappings` to `scope`, `native_member` and `row_key`.
For the resolver's evidence object, distinguish native value-set vocabulary from
its canonical validation type. The owning [Foundation Value Sets contract](../../manage-project-foundation-value-sets/ora-resource/ora_input_validation.md)
uses `INDEP` for Independent validation; normalize that evidenced native code to
`definition.ValidationType: INDEPENDENT`, and keep `FORMAT` unchanged. Retain
the raw code, canonical code, source member/field and target-bound source reference
in the preparation provenance. Do not rewrite the downloaded authority or add a
column to the resource ZIP. Unknown codes and dependent, subset or table validation
remain held without their declared validator. Normalization does not waive complete
enabled/effective membership or any other applicable format constraint.

Each mapping retains segment, business label, context, storage column, native
header, intent, value and export source. Optional clears produce an empty native
cell under the existing task serialization contract; required/read-only clears
are rejected. Actual saved clearing must still be verified after approved import.
The helper checks local evidence consistency, not the truth of external receipts.
`execution_ready` covers DFF preparation only; Core validation, immutable preview,
approval, native import and independent readback remain required. No delete,
resource rename or metadata-configuration route is added.

### Bounded existing-context transition

For a changed context or explicit selector clear, acquire the unique scoped
context-selector row from
`ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv`: nonblank SegmentCode,
ColumnName ATTRIBUTE_CATEGORY, confirmed ReadOnlyFlag N and known RequiredFlag;
clear requires RequiredFlag N. This native schema has no EnabledFlag column.
Old and new context definitions separately require their actual enabled state.

The resolver constructs global/old/new ownership before applying fields. Every
old/new contextual Attribute column needs exactly one explicit final set or clear,
even when blank in the baseline. A shared old/new column resolves against the new
context and its value constraints; old data is never an implicit new-context value.
Old-only columns require explicit clears. Qualify an ambiguous departed-field clear
with the field's `context` business name/code; this qualifier is valid only for an
old-only clear, never a departed-context set. Clearing a context requires explicit
clears of all its old contextual columns as well as the selector intent.

The bounded route holds global/context collisions, multiple owners, unsupported
old/new or enabled-global storage, nonblank affected cells without a known old owner, and missing affected
intents. Departing contextual fields must be enabled, writable and optional;
required/read-only departures need a separately verified contract. Final-context
fields must be enabled/writable with known constraints and satisfy required/value
rules. Globals and unrelated opaque cells remain copied from the complete baseline.
Any failure returns no partial cells or ZIP-ready remainder.

Returned `context_transition` records old/new codes, selector evidence and each
affected column's old/new owner and explicit final action. `desired_state` includes
the discriminator and affected fields; `clear_intents` includes an explicitly
cleared selector. Merge only into the returned native member/key. This is offline
preparation, not native saved-state proof; retain normal approval/import/export
verification for both transitions and clearing.

## DFF blocker recovery and scope

| Observed condition | Supported next action | Prohibited inference |
|---|---|---|
| Business segment/context name resolves uniquely in complete same-target metadata | Use its scoped mapping and exact context code; continue without asking the customer for native Attribute columns or IDs | A prompt or context label is not itself the serialized code |
| Requested context/segment is absent from the complete exact-scope export | Report target configuration missing with inspected code, scope and authority; ask for a business choice only if an alternative is wanted | Never invent UT_CTX, ORG_CTX, Equipment Tag, Local Tag or a column from illustrative examples |
| FORMAT value set has a verified maximum but no enumerated restriction | Enforce its actual type/format/maximum; disclose that no A/B membership rule exists in that target | Do not call C invalid merely because a review example assumed A/B |
| Export/API definition evidence is incomplete or inaccessible | Report the missing acquisition step; complete the existing supported read-only evidence route or use complete customer-confirmed target configuration with its provenance | Incomplete discovery does not prove a segment absent or a flexfield undeployed |
| Conflicting contexts, conflicting writes or wrong scope supplied in one business batch | Apply local conflict/ownership validation before ZIP; retain the exact conflicting intent | Do not remove the local guard or claim an unexecuted outcome |
| Actual target context or restricted value set needs creation/deployment | Report the separate configuration prerequisite; this task creates resource data only | Skill maintenance is not permission to deploy metadata or change reference setup |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| NLR.CHECK_EVIDENCE | step | 2 | evaluate_result | verified->NLR.APPLY_DEFAULTS;missing->NLR.RETURN_ISSUES | NLR.VALIDATE_INPUT | stop | Verify captured baseline, applicable equipment/DFF evidence and supplied/defaulted/preserved business dates under their contracts; no external calls. Unresolved dates or applicable authority cannot pass |
