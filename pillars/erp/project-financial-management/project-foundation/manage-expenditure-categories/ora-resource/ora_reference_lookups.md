# Reference Lookups

Source: retained Expenditure Categories design notes and the developer-approved existing-field resolution enhancement. DFF values remain optional. Current target-bound Foundation DFF exports, acquired through the shared exporter, supply field names, labels and mappings. This does not authorize DFF configuration creation, deployment or alternate transport.

## Source Provenance

| Source | Stable Reference | Confidence and Boundary |
|---|---|---|
| Inherited design and historical import narrative | Repository revision cb60751938692ee3e6c4dca9efcc872b347d39df, this task's ora_input_validation.md and ora_reference_lookups.md; original input-validation SHA-256 f110f0dbf8f33ea44fe0be5be7d336123174b4c7b0e48d01d8ea842ebc8d638a | Traceable authored source, not primary execution evidence. The original design attachment and historical receipts are not packaged; do not claim they are linked or independently verified here |
| Current public product release check, 2026-10-30 | https://docs.oracle.com/en/cloud/saas/project-management/ redirects to https://docs.oracle.com/en/cloud/saas/project-management/26d/index.html; 26D tables book https://docs.oracle.com/en/cloud/saas/project-management/26d/oedpp/index.html | Latest product landing and book retrieved as 26D. The attempted 27A books page was not retrievable. This checks public documentation availability, not the target's installed release |
| Older public category-table reference | https://docs.oracle.com/en/cloud/saas/project-management/25d/oedpp/pjfexpcategoriesb-11845.html | Explicit 25D fallback for static table/DFF identity only. The specific category-table page was not retrieved in 26D; current-release column/UI/import parity is not established by this older source |
| Current execution authority | Same-target native template and complete exports acquired by shared.setup-export.task-level-export under the active approved workflow | Runtime artifacts, identity and supplied DFF configuration must pass the existing rules; historical counts and public table definitions cannot substitute for them |
| Existing-field metadata authority | Developer-approved workflow and the shared task-level exporter contract; exact task PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS | Foundation metadata and category-value exports are different artifacts. Supplied or live task/catalog context is supported when no dedicated Foundation DFF pillar skill exists. A verified export establishes exported configuration, not deployment or transaction acceptance |

## Local Lookups

Value-set source check, 2026-11-06: the Applications Common landing
https://docs.oracle.com/en/cloud/saas/applications-common/ redirects to 26D.
Its current REST definition at
https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-get.html
distinguishes the character count MaximumLength from the character bound
MaximumValue and separate numeric/date/timestamp bounds. These definitions do
not establish target-specific applicability, collation or comparison semantics.
Do not infer them from a numeric-looking bound, a free-text description or a
successful manual category save.

The 26D format-only applicability rule at
https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/validation-type-options-for-value-sets.html
requires a character value-set code ending in _VALIDATE_CHAR_MINMAX to enforce
character minimum/maximum values. This task's character reader checks the exact
acquired code suffix, retains the bound and reports it non-applicable when the
suffix is absent. When present, the bound still requires verified comparison
semantics; this rule does not authorize a guessed lexicographic comparison.
The 26D Security section at
https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/overview-of-value-sets.html
limits value-set data security to independent, dependent or table validation.
For FORMAT with SecurityEnabledFlag null, empty or N, report non-applicability
from that validation-type scope without rewriting the acquired flag. An
unexpected enabled Y still requires an owner explanation. These verified
applicability rules take precedence over generic nullable-property handling.

The user explicitly selected the exported category data as the baseline for
clarifying identity. This permits snapshot reconciliation, not live-existence
claims or automatic reuse across targets.

The local lookups below read immutable artifacts returned by declared owning
services. They do not acquire data themselves. Before DFF resolution, the
coordinator obtains the named Foundation configuration export and value-set
evidence through the service handoff below. Do not classify arbitrary caller
values as authoritative configuration or require the customer to know a column.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_expenditure_category | Category-name reconciliation | Complete unfiltered target-native data export supplied through the approved task-level export workflow; selected target and exact requested name | Require matching task/target, intact archive, correct category headers and complete rows; compare exact ExpenditureCategoryName without fuzzy matching; retain export timestamp | Snapshot match count and category state including description, dates and DFF values | Zero means absent in this snapshot only; one means reconcile; multiple block; failed/incomplete read is unknown. Obtain a fresh approved export if current-state evidence is required |
| verify_expenditure_category_readback | Original import reaches terminal success or requires reconciliation | A separately acquired complete target-native data export from the approved task-level export workflow, timestamped after the original submission; approved category values and pre-import baseline | Resolve exact category name uniquely; compare name, description, start/end dates and requested supported DFF values; compare unrelated category rows to retained baseline; do not mutate translation rows | Verified field differences, unchanged unrelated rows and explicit unmatched/mismatched values | Missing, multiple, incomplete, pre-submission or wrong-target evidence cannot establish success; retain original request identity and hold retry |
| resolve_expenditure_category_dff | Requested DFF set or clear | Verified same-target Foundation DFF export, safe receipt, current category native headers, business field/intent requests and applicable value-set evidence acquired through the declared service handoff | Run scripts/resolve_dff.py read-only preparation. Select exactly one parent by application identity and PJF_EXP_CATEGORIES_DESC_FLEX; match exact SegmentCode, Name, Prompt or SegmentIdentifier without fuzzy aliases. Join every child with both parent keys; keep global, context selector and ordinary context-sensitive branches separate. Require explicit/preserved applicable context, enabled writable fields and supported native columns | Return resolved segment, branch/context, exact category header, requested intent and provenance; retain baseline cells and report logical clear separately. Resolve ApplicationId from the export | Ambiguous labels require clarification. No match is field_not_exported, not proof of absence. Unknown evidence, constraints, conflicts or unsupported context changes block preparation; never return a partial category row |

## Read-only Service Handoff

These operations are selected by the active project workflow; the offline reader
has no HTTP client. Reuse services, not copied export/authentication logic.

1. When DFF values are requested, resolve the exact Foundation task using
   shared.setup-export.task-level-export with task code
   PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS, offering Project
   Financial Management, functional area Project Foundation. Request populated
   setup data, not a template. The shared service checks live/catalog task
   eligibility, authenticates through the core OAuth service, initiates once,
   polls the original process and saves the ZIP under the current project's
   exports directory. Missing dedicated Foundation pillar guidance does not
   prohibit this documented standalone shared-export route. Do not substitute
   the PJC-only Costing task, browser discovery or a guessed REST endpoint.
2. Reuse an existing same-target/task export only when its integrity, capture
   time and configuration freshness meet the current workflow's explicit
   not_before threshold. Refresh after a target/configuration change. Retain
   safe source reference, environment, exact target origin, task, process ID,
   capture time, completion observation and SHA-256. A completed flag plus
   downloaded verified FileContent can establish an acquired snapshot; preserve
   unavailable explicit status codes rather than inventing SUCCESS.
3. Resolve each distinct ValueSetCode through
   core.fusion-api.apps-common.value-sets. Its read-only definition and values
   routes use core.fusion-api.rest-api-client. Resolve the exact returned
   identifier, check datatype and applicable rules; follow pagination for
   independent values and check enabled/effective eligibility. If the returned
   definition omits required constraints, use the approved owning Foundation
   value-set export through the same shared exporter, or block the affected
   request. A value-set name never establishes its datatype, maximum length or
   membership. Do not query arbitrary table SQL, create values, or treat an
   inaccessible definition as unrestricted.
4. The offline reader supports verified character FORMAT and INDEPENDENT
   definitions. Other validation types need a declared context-aware validator;
   stop rather than approximating dependent/table validation. Defaults, hidden
   controls and configured metadata do not prove deployed UI behavior. Preserve
   known deployment blockers; verify saved values after the approved category
   import before claiming business acceptance.

## Offline Reader Input and Output

scripts/resolve_dff.py is an offline preparation helper, separate from the
shared export client. Invoke with --archive, --receipt, --request and --dry-run.
It prints proposed cells or a blocking result; it never writes a ZIP, persists
inputs, opens a browser, imports or deploys. Keep input/output with the owning
workflow's allowed runtime material; do not save captured Data Loader sessions.

The coordinator supplies a sanitized receipt containing environment, target,
task_code, process_id, process_completed, captured_at, sha256 and source_ref.
These are observations bound to the original acquisition, not customer guesses.
The request contains environment, target, not_before, current native_headers,
operation (create/update), fields (value-only or intent: set with nonempty
value, or intent: clear without value), optional exact context,
application_id, request_ref and value_sets evidence. Updates require the complete
verified existing DFF baseline, including known blank cells. Explicit context
changes remain blocked. A clear is a logical preparation result: cells retain
the baseline, clear_intents and desired_state identify the requested change,
and execution_ready is false until native DFF clear encoding is established.
No-field requests skip this lookup and
must not be described as DFF-validated.

Each value_sets entry is keyed by exact ValueSetCode and contains environment,
target, captured_at, source_ref and definition (ValueSetCode, ValueDataType,
ValidationType and integer MaximumLength), plus the complete rule-bearing
projection: ValueSubtype, UppercaseOnlyFlag, ZeroFillFlag, SecurityEnabledFlag,
Precision, Scale, MinimumValue, MaximumValue, MinimumValueNumber,
MaximumValueNumber, MinimumValueDate, MaximumValueDate, MinimumValueTimestamp
and MaximumValueTimestamp. Request these fields through the declared value-set
owner in step 3. Retain acquired JSON types and explicit null optional bounds;
never omit an inconvenient property. Missing keys are unknown, not unset.
Subtype must be explicit; flags must be acquired Y/N strings, not copied
documentation defaults. Null subtype or flags remain unknown unless the
documented validation-type scope proves that property non-applicable, as with
FORMAT value-set security. Missing keys are never filled from a default.

The reader checks length and independent membership itself, records explicit
unset bounds and disabled flags as not applicable, and preserves TEXT literally
without conversion. For every other configured property the owning assisted
evaluator must provide one constraint_evaluations entry:

| Field | Required Content |
|---|---|
| constraint | Exact rule-bearing property name |
| observed_value | Exact acquired property value and JSON type |
| value | Exact requested character value |
| definition_ref | Same source_ref as the bound value-set definition |
| definition | Complete acquired definition used in this evaluation; must match the current definition including JSON types, not merely the bound being checked |
| source_ref | Safe reference to actual owning-service or authorized source evidence for applicability and comparison |
| reason | Source-backed applicability explanation and, if applicable, the comparison performed and observed result |
| applicability | applicable, not_applicable, or unresolved |
| result | passed or failed for applicable; not_applicable for non-applicable; unresolved otherwise |

Do not create authority assertions from names, descriptions, API property labels
alone, manual category exports or successful UI saves. The declared value-set
owner and its verified sources supply the facts; the offline reader verifies
consistency, not the truth of an external assertion. No contract here authorizes
ignoring a configured bound or guessing lexicographic/numeric comparison.
Unsupported semantics remain a precise evidence gap, with source disagreement
retained. The former applicable_rules_checked/validated_values blanket assertion
does not satisfy this contract. Older callers must acquire the full projection
and rule-specific evidence, without synthesized migration defaults.
INDEPENDENT additionally requires membership_complete and allowed_values after
enabled/effective checks. This is a normalized service-evidence handoff, not a
new Fusion payload schema. The reader checks local consistency; it cannot
authenticate the truth or completeness of supplied external observations.

The returned cells use exact category headers: for example storage ATTRIBUTE2
maps to Attribute2, not to a column named after its prompt. Global field input
does not invent a context. Context-sensitive input sets/preserves the exact
AttributeCategory. Output remains a preparation result, not saved-state proof.
Each set mapping also returns constraint_checks and their authority references.
An invalid_value result identifies a verified violation. A constraints_unknown
handoff identifies the exact unresolved constraint and completed checks; it is
not proof of invalid business input or Fusion rejection.

## DFF Constraint Evaluation

| Situation | Required Evaluation | Result |
|---|---|---|
| Character count exceeds acquired positive integer MaximumLength | Compare length without truncation | invalid_value naming MaximumLength |
| Optional bound explicitly null or empty in complete definition, or flag explicitly N | Record unset bound or disabled flag from acquired metadata | not_applicable for this property only |
| ValueSubtype TEXT | Preserve literal character value without conversion | passed; do not infer range applicability |
| Configured bound, enabled flag, other subtype, precision or scale | Require exact-value source-backed applicability and comparison from declared owner | Accept verified passed or non-applicable result; invalid_value only for verified applicable failure |
| Character minimum/maximum bound without exact _VALIDATE_CHAR_MINMAX code suffix | Apply the current documented code-suffix prerequisite and preserve acquired bound | not_applicable, with Oracle source and exact definition reference; length still checked |
| Character bound with _VALIDATE_CHAR_MINMAX code suffix | Require source-backed applicable comparison; do not infer collation from text or numeric appearance | constraints_unknown naming bound until comparison evidence is established |
| FORMAT SecurityEnabledFlag null, empty or N | Apply documented validation-type security scope; preserve nullable flag instead of defaulting it | not_applicable with source and definition reference |
| Missing metadata, unbound/repeated/missing evaluation or unresolved applicability | Preserve whole requested category and return exact missing evidence and resume action | constraints_unknown; no partial row |
| Independent request has no affected additional field | Evaluate its own inputs and gates | Continue independent preparation and checks; do not inherit another request's blocker |

Never drop a held category's additional field. Independent requests may continue
preparation, but an agreed all-record bulk package must retain its membership.
Only the owning workflow may explicitly change scope; this reader does not
submit partial batches or promise import atomicity.

## Missing-field Handoff

First distinguish absent export content from incomplete/excluded/protected
scope. Keep unavailable coverage unknown. Only when field absence is confirmed,
ask: Would you like to configure an additional field, select an existing field,
or explicitly continue without it? Do not create a root DFF or allocate a free
column from a no-match result. A disabled/read-only field is not a missing field.

The coordinator retains the original category request, target, exact parent,
requested field/value/context, source references and unresolved reason. If the
customer chooses configuration, return these facts to the Implementation Router
for the owning Foundation configuration workflow. This skill does not invoke
PJC-only configuration or sequence another task internally. Until a supported
Foundation creation route exists, disclose that precise capability gap and keep
the affected category request paused. Yes begins that journey; it is not approval
of an unspecified configuration write. After a separately verified change, the
coordinator reacquires metadata and constraints and revalidates the retained
request before its normal preview/approval. Explicit omission changes the
request and requires re-preparation; never silently drop requested DFF data.

## Usage Evidence

No complete dependent-usage lookup contract is established. Ordinary To Date
changes rely on Fusion business validation; do not infer or claim complete
usage checks from an export, screenshot or impact notes.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Source authority or supported acquisition contract missing | Stop the affected request with a missing-execution-contract reason; do not invent an endpoint or use a browser/API fallback. Supported create reconciliation uses only the declared export snapshot lookup |
| Category data export available | It provides a snapshot, not an automatic substitute for complete current identity, DFF configuration or dependent-object evidence |
| DFF omitted | Skip new DFF acquisition for a basic request; do not require customer mappings or claim DFF validation. Preserve complete baseline cells on update. Honor any already-known applicable required-field/default blocker; blank template cells are not clear instructions |
| DFF supplied | Acquire/reuse metadata and constraints only through the declared service handoff, then resolve requested fields offline. Conflicting customer mappings cannot override current metadata. Native Fusion validation remains enabled |
| DFF storage identity | Oracle table documentation identifies PJF_EXP_CATEGORIES_DESC_FLEX on PJF_EXP_CATEGORIES_B; a seeded code does not establish configured segments or value-set rules |
| Native template includes DFF columns | AttributeCategory and Attribute1 through Attribute15 are present in the historical template; validate the current target template and do not infer DFF clear encoding |

The older public table reference and current-release retrieval gap are recorded
above. Native exported values are not reusable customer configuration defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXPCAT.RESOLVE_REFERENCES | step | 2 | reference_lookup | resolved->EXPCAT.APPLY_DEFAULTS;failure->EXPCAT.RETURN_ISSUES | EXPCAT.VALIDATE_INPUT | stop | Resolve identity and applicable DFF evidence before defaulting; read-back applies only after the owning workflow returns original submission evidence |
