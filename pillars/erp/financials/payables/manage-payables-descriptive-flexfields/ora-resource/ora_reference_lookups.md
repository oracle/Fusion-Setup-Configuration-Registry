# Payables DFF Reference Lookups

Source: the enclosing task skill's Payables DFF Scope and Selection and
Column Selection Override; core DFF references/validations.md. Paths below
are repository contracts, not independently refreshed Oracle documentation.
Resolve workflow prerequisites before any live call. No lookup authorizes a write.

## Local Lookups

The baseline authorities are the current task export and supplied current
Manage Payables Descriptive Flexfields setup-page evidence. The latter can
establish task membership and assignments when a DFF is omitted. ApplicationId
and mapped DFF codes follow this skill's Payables defaults. Parent Name,
Description and Delimiter come from the current export, or are derived from
SKILL.md when its selected parent is omitted. See the
[parent metadata workflow](../references/parent-metadata-and-package.md).
No browser navigation or standalone discovery API is authorized. Separate
registration/usage metadata remains optional evidence.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_payables_dff_baseline | Before defaulting or validating a selected DFF | Current-data export produced by shared.setup-export.task-level-export for AP_MANAGE_PAYABLES_DESCRIPTIVE_FLEXFIELDS; current setup-page evidence in the task context as specified in Lookup Execution Rules; documented Payables business-object/table/DFF inventory; separate column-registration and usage metadata when present; requested business object, optional application/DFF pair and scope | Inspect actual members and distinct application/DFF pairs plus accepted setup-page evidence; verify supplied identities too; match exact application/DFF, environment, task and intended business-object level; require one confirmed selection per requested level, then exact parent context and update identity; use the alternative evidence contract for omitted DFF rows; distinguish an explicitly verified empty configuration from missing assignment evidence | application_id; flexfield_code; selected storage table for segment requests and all evidenced usages; parent ContextCode where applicable; exact existing rows or evidenced empty scopes; supported members and headers; complete occupied-column and sequence evidence including disabled contexts/segments and earlier proposed assignments; per-fact evidence source, observation time and coverage; explicit registration/usage restrictions when present, with absence recorded without claiming independent registration verification | Present evidenced candidates for selection; missing identity, unmapped level, unresolved storage identity for segment requests or incomplete assignment coverage blocks preparation; absence of selected-DFF export rows alone is not a no-match when the alternative evidence contract is satisfied; do not block or request confirmation solely because separate registration/usage metadata is absent; pass resolved evidence to the Payables availability policy in ora_design_enforcement.md; default an omitted Payables application ID to 200 and derive unambiguous documented DFF codes without user confirmation; do not guess a member name or overwrite conflicting identities |
| resolve_payables_dff_parent_metadata | Before native candidate preparation/validation | Exact selected DFF; Payables application default 200; current task export; SKILL.md inventory and Native parent metadata defaults | Preserve one exact current parent row including blanks; if omitted, derive Name, Description and Delimiter from SKILL.md; reject ambiguous mappings or conflicting explicit identity | Native parent row with current_export or skill_defaults provenance; skill path/version for derived values | No browser fallback or technical-metadata questions; missing source definitions block derivation; do not present derived fields as observed target values |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_payables_dff_value_set | For each distinct nonblank ValueSetCode in requested segments before package preparation and final candidate validation | Exact ValueSetCode; confirmed target environment; resolved segment Data Type and ColumnName family | GET /fscmRestApi/resources/11.13.18.05/valueSets through core.fusion-api.apps-common.value-sets and core.fusion-api.rest-api-client | ValueSetCode, ValueDataType | Inspect collection results across pagination; compare ValueSetCode exactly with requested code; require exactly one match in target environment; compare ValueDataType with resolved type and column family | Verified ValueSetCode; ValueDataType; compatibility evidence per segment | Missing, ambiguous, inaccessible or incompatible definition blocks preparation; report the code and safe diagnostic; do not create a definition or alter values |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| No DFF code supplied | Obtain a current-data task export through the declared shared workflow before inspecting local artifacts; a guessed DFF code is not an export prerequisite |
| Selected DFF rows absent from a successful current-data export | Check current setup-page evidence using the alternative evidence contract below; do not classify the DFF as unsupported, outside the task or unconfigurable solely because no parent, global-segment or context-sensitive rows were exported; do not claim that lack of segments is the proven reason for export omission |
| Alternative evidence contract: identity | Accept supplied current setup-page observations from Manage Payables Descriptive Flexfields in the confirmed target environment. Retain observation time, page/task name and source reference. Resolve the exact DFF code and application ID from the documented mapping and Payables default; require intended business-object level and evidence its configuration can be opened in this task. Reconcile exposed target identities; default application ID to 200 within Payables scope without asking the user. A code or derived parent field alone does not prove membership or assignments. Do not navigate a browser |
| Alternative evidence contract: assignments | Require coverage of all global segments, all contexts and every context's sensitive segments for the selected application/DFF, including disabled entries and all pages/filters. Record existing identities, columns, sequences and exact parent links, or explicit empty results per scope. An empty segment region does not prove there are no other contexts. A user statement of not seeing segments without coverage details is incomplete evidence, not an empty baseline |
| Alternative evidence contract: reconciliation | Use the export for authoritative package members, headers and parent-key structure; use the setup page for omitted-DFF identity and assignment facts. Preserve all exported assignments and restrictions. If page and export disagree about an identity or assignment, resolve observation timing and refresh the affected evidence before preparation; never silently prefer an empty page, discard exported rows or use stale evidence |
| Alternative evidence contract: resolved result | Return identity_source and assignment_source as current setup-page evidence with its references and coverage; retain export source for package format. Record ApplicationId source separately as Payables default and DFF-code source as documented mapping when derived; do not label defaults as page-observed facts. A verified empty global scope and empty context list permits first global-segment or context creation under normal defaults; existing empty contexts remain valid parents. Do not require a dummy segment, a prior import or creation of the registered DFF itself merely to obtain an export row |
| Failed, template-only or incomplete task export | Stop and report the exact evidence gap; a failed or template-only export or missing segment-assignment members is not evidence of an unused column; do not substitute an older export, treat a documentation candidate as assignment evidence, use browser navigation or invent a metadata API |
| Required evidence unavailable | Derive parent fields from SKILL.md, without a browser fallback or asking the user to transcribe technical metadata. Request only unresolved business-object selection or missing current scope/assignment evidence through supplied sources; preserve confirmed facts and report exact remaining gaps. Unknown skill mappings or missing derivation rules block preparation; do not invent values or an API |
| Separate column-registration or usage metadata absent | Continue with resolved baseline evidence when the required identity, scope and assignment evidence is complete; record that separate metadata is absent and pass the evidence to the Payables availability policy in ora_design_enforcement.md without requesting registration or usage confirmation |
| Separate column-registration or usage metadata present | Preserve all explicit restrictions and evidenced usages in the resolver result for ora_design_enforcement.md; do not discard conflicting metadata or replace it with an assumption of availability |
| Existing segment references a value set | That reference is not proof of current validity; run the definition lookup |
| Several DFFs selected | Keep separate identities, evidence and results; respect authoritative task-package structure |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PDFF.BASELINE | step | 20 | evaluate_result | resolved->PDFF.DEPENDENCIES;blocked->PDFF.ERROR | PDFF.INPUT | stop | Resolve Payables default application identity and documented DFF mapping; resolve current export or supplied setup-page task membership and assignments using resolve_payables_dff_baseline;block unresolved evidence or conflicts, not omitted export rows or absent separate registration metadata |
| PDFF.VALUE_SETS | step | 50 | reference_lookup | verified->PDFF.DESIGN;not_applicable->PDFF.DESIGN;blocked->PDFF.ERROR | PDFF.DEFAULTS | stop | Run verify_payables_dff_value_set for requested segments;not_applicable only for a context-only request with no segment value-set references |
