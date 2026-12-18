# Payables Document Sequence Error Handling

This file owns task-specific diagnostics and stop-before-retry behavior. The
runbook and Core executor own processing, payloads, writes and verification.
Do not infer a failure cause from an unrelated defect or another entry path.
A missing optional default is not an error.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Application-level Manual or Automatic assignment creation is rejected solely by the former determinant-only restriction | Use the generic Payables DocSeqWS assignment contract on an existing Automatic parent, with empty included DeterminantValue, validated requested MethodCode and explicit StartDate; omit EndDate when omitted. Do not ask for a ledger/LE/BU identity, switch scope, coerce the method to Both or invent an end date. Retain current target checks, Core preview/approval and independent readback. |
| UI-created application-level assignment is supplied as capability evidence | Preserve it as developer-reported UI evidence. Do not claim an FSM import succeeded or reuse its category, method or dates for another request. Resolve the requested references and reconcile existing child keys and overlaps before creating a candidate; never replay an already matching assignment. |
| Missing or ambiguous determinant/category | Identify the unresolved reference and bounded choices within authorized scope; request correction without picking the first match. |
| Ledger/Legal Entity create rejected solely under the former assignment-only restriction | Use the Ledger and Legal Entity Definition-Create Contract for native A/G/M definitions with zero or explicitly requested children. Re-evaluate the exact target schema, references, collision/conflict evidence and Core binding; the resource extension is not proof of a successful live import. Do not convert the request to an existing-parent assignment or another determinant scope. |
| Definition-only Ledger/Legal Entity request has no specific identity or category | Do not request an assignment determinant, category, method or child dates solely to establish the parent scope. Use a native header-only child member. Resolve any supplied identity as context without creating a child or inventing a definition selector column. |
| New Ledger/Legal Entity parent is absent from current exports | Absence is expected only after the required scoped collision search completes. Link requested children to the full proposed parent by the exact qualified Name and matching ApplicationId; let shared parent-first loading supply its generated ID. A collision, incomplete baseline or ambiguous reference still blocks preparation. |
| Combined Ledger/Legal Entity create has conflicting proposed children | Return the specific conflicting candidate pair and scope using the design predicate; stop before preview/submission. Do not rely on backend overlap rejection or silently drop, shorten or change a child. |
| Combined create saves only a parent or a subset of children | Report each independently verified parent and child result and the missing/failed/unverified rows. Preserve Core errors and applicable ProcessLog; use approved same-task readback to reconcile. Do not replay the full package or create a replacement automatically. |
| Omitted audit table on generic Automatic, native BU A/G/M definition-only create or native Ledger/Legal Entity A/G/M create | Omit AuditTableName when no audit table is requested. The generic definition-update contract for setting/clearing that field does not extend to BU/Ledger/Legal Entity maintenance. |
| Gapless or Manual BU creation is converted to Automatic or rejected solely by an Automatic-only restriction | Preserve the user's Type G or M and select the same native BU task/service used for A. Apply the target enabled/effective lookup and type-specific input/default rules, including no Manual InitialValue default. Do not broaden maintenance or transaction-numbering claims. |
| BU-scoped definition create is routed to the generic Payables import | Stop before submission and prepare the native ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU package with DocSeqBUWS under the Business Unit Writes contract. Do not add DeterminantType, relabel metadata, request an assignment solely to establish scope, or reuse another package's approval. |
| BU definition creation is reported from generic-only readback or job success | Leave creation unverified. Obtain approval for a fresh exact native BU populated export, compare all effective definition values and counts, and preserve the prior definition/assignment baseline. Do not replay the import or create a replacement. |
| Source defines no default for a field | Record no default. Request an explicit value only for a required field; keep optional input absent. Do not label missing defaulting as incomplete authoring or silently invent a value. |
| Documented model rule has no contradictory target observation | Apply the documented rule; do not add a source-age requirement or invent a missing default. A concrete runtime/schema contradiction must be reported separately. |
| Equivalent or conflicting current configuration | Return the design gate's no-op/conflict finding and the relevant scope; do not replay a create or silently replace setup. |
| Unknown route, schema, field-specific null behavior or metadata version | Report the exact remaining task-specific behavior before execution. Shared empty/omitted/date conversion is documented; do not reopen it as a generic unknown or infer generic service create support from another task. |
| Completed export omits required determinant objects | Report a partial inventory and the missing scopes using resolve_payables_sequence_export_objects. Return the relevant task selection to the router; do not silently submit another export or infer that the missing sequences do not exist. |
| Qualified supported exports omit enterprise/seed-set columns | Apply Scoped Uniqueness and Reporting in the design resource: record unrestricted assurance as NOT ASSESSED, not a package validation blocker solely for missing columns. Retain known-collision, incomplete supported-scope, import approval and independent-readback checks. |
| Sequence visible in the UI is absent from the ZIP | Compare its determinant type with package object coverage and application scope. The task page and export can cover different scopes; do not assume pagination or a row cap without evidence. |
| Audit state differs from the requested setting after import | Preserve the actual entry path, target release, requested fields and independent readback. Return verification failed; do not switch routes, add AuditFlag to CSV, invent a fallback or replay the write as a repair. |
| FSM CSV import accepts an apparently overlapping assignment | Return the independent conflict evidence to the design gate with scope, dates, method and process context. Do not assume the importer enforced overlap checks or infer a defect cause; no automatic delete, end-date, replacement or retry. |
| Ledger assignment comparison reports a missing Name attribute | Compare actual business-object metadata and XmlNodePath with the native package. Do not fabricate a Name column, rename the qualified parent reference or change metadata to suppress the error. Report the concrete mismatch. |
| Assignment CSV has headers but no data rows | Report zero exported assignment rows within this package. Do not claim the environment has no assignments or that populated child linkage has been validated. |
| Assignment EndDate set or clear is rejected or readback differs | Preserve the actual status, ProcessLog and fresh same-task exported value. Report the update as failed or unverified even if initiation or import succeeded. Do not reinterpret an omitted header as a clear, replace the child, retry the import or substitute another route. |
| Clearing or extending assignment EndDate introduces an overlap | Stop at the design gate using its full resulting-interval conflict evidence. Retain the current assignment; do not shorten another assignment, change a key or invent an end date to make the update pass. |
| Task CSV export times out or its dispatch outcome is uncertain | Preserve TaskCode, API ProcessId when returned, environment, last status and elapsed wait. Use the shared export result helper to resume the same process only after the requested bounded wait expires and the user asks to check again; never replay the create request automatically. |
| Gapless contention, timeout or uncertain completion | Preserve the original request/content identity and reconcile through the selected Core status workflow. Use dataLoaderDataSets and dataSetErrors; retrieve applicable FSM ProcessLog through Core. No automatic write replay. |
| Partial import failure | Preserve confirmed per-record outcomes; reconcile failed and uncertain rows before preparing a retry. Never classify the whole import as successful. |
| Job accepted but saved state absent or different | Return accepted/unverified or verification failed. Use find_payables_sequence_state for a fresh exact-task target export and compare requested fields, parent links and unchanged baseline. Never report persistence from job acceptance alone. |
| INVALID SEQUENCE or INCONSISTENT VOUCHER INFO | Preserve the observed diagnostic text and confirm its target-specific meaning before selecting a corrective action. |
| Supplied invoice voucher conflicts with enforced sequencing | Explain the existing policy and separate invoice-import scope; do not disable ledger enforcement or change sequencing policy automatically. |
| Chronological invoice validation fails | Diagnose accounting-date order within the same legal entity and sequence using the owning transaction workflow; do not infer a global date maximum or consume a sequence number. |
| Authentication or authorization failure | Return the selected Core workflow's classified result; never infer privilege codes or repeat a write to test access. |
| Determinant-specific pillar skill absent | No action is needed: those skills are not dependencies. Use the selected FSM code and explicit instructions in this skill through shared/Core services; a real schema, reference, access or binding failure remains blocking. |
| Conflicting source statements about audit treatment | Apply the scoped evidence and operation rules recorded in this skill. Generic/BU omission evidence does not certify an explicit Ledger audit value or clear. Return only the unresolved requested field behavior; do not load another pillar skill or silently choose a fallback. |
| Source branch registry differs from its source text | Source branch registries are authoring provenance only. Runtime uses this skill's current registry and source rules; do not load or require a determinant-specific registry. |
| Source versus target reference differs | Return the unmapped target application/module/determinant/category and require a verified target mapping. Do not treat source numeric identifiers as target identities. |
| One task succeeds and another fails | Preserve per-task and per-row outcomes, actual logs and retained configuration. Verify successful writes independently; hold failed/uncertain work for reconciliation without replaying the whole migration. |
| Requested saved field is not exported | Mark that field unverified and identify the missing independent read contract. A matching visible subset does not prove every intended setting. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Missing or malformed request facts | Correct the identified input and rebuild the candidate through the runbook |
| Catalog mismatch | Requested task/object/route does not match current metadata | Reconcile exact task and operation evidence before continuing |
| Auth/authz | Selected workflow cannot access the target or determinant scope | Resolve access through the owning Core workflow |
| Transport/environment | Unavailable endpoint or interrupted request | Reconcile uncertain mutation state before any retry |
| Fusion API | Backend rejects configuration or an assignment | Disclose the observed response safely and correct the qualified candidate |
| Process timeout | Accepted process has no conclusive final status | Resume the original export through its shared result helper. For import use core.data-loader status lookup with the original request or UCM Content ID, dataLoaderDataSets and dataSetErrors; applicable FSM ProcessLog uses returned FsmTaskCode and FsmMigRequestId. Preserve partial state and do not initiate again |
| Process failed | Import reports failure or partial completion | Reconcile record-level outcomes and retain partial successes |
| Artifact persistence | Required evidence cannot be written | Report the missing artifact and stop before relying on it |
| Approval blocker | Selected Core execution approval is absent or stale | Return to that executor's exact preview/approval contract; do not add a second approval prompt |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Authoring readiness | Exact task identity, incomplete node, source file/line/column, missing contract and safe next action |
| Validation or design failure | Failing business requirement, sanitized scope, unresolved dependency and requested correction |
| Uncertain execution | Original environment/task and request/process evidence, last observed status, elapsed wait and safe Core read-only reconciliation path; distinguish accepted, completed and independently verified |
| Completion | Separate export-process completion, supported inventory coverage, scoped package/collision validation, unrestricted uniqueness assurance and verified saved configuration. State included/missing scopes, snapshot times and definition/assignment row counts. A scoped PASS must not be presented as unrestricted uniqueness, import authorization or verified insertion |
| Evidence handling | Redacted facts and evidence references only; no credentials, protected payloads or tenant identifiers in repository resources |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Registry contains reachable incomplete contracts | Do not present the task as ready or invent the missing endpoint, schema, privilege or local authority. |
| Previous mutation outcome is uncertain | Do not automatically repeat import, POST, PATCH, DELETE or a loader operation. |
| Ledger/category/localization prerequisite is absent | Do not create or modify it as a side effect of sequence configuration. |
| Only archive/parser/mock validation passed | Do not claim create, update, persistence, chronology or performance qualification in Fusion. |
| Another route or operation has a successful result | Do not infer that the selected task, target or requested fields are qualified. New Ledger/Legal Entity authoring support is not live success evidence. Require the applicable contract and independent saved-state verification; delete support remains outside scope. |
| Successful generic export or a known task/object mapping | Do not claim complete ledger/legal-entity/business-unit data, Payables-only filtering on the common tasks, or qualified import support. |

## Task Nodes

APDS.RETURN_RULE_RESULTS returns accumulated task-rule results to the invoking
validator. It is not a saved-configuration success signal. APDS.DIAGNOSE accepts
any failure transition, so it has no AND-joined success prerequisites.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APDS.RETURN_RULE_RESULTS | terminal | 50 | terminal | none | APDS.ENFORCE_DESIGN | stop | All applicable task rules passed; return findings without asserting a Fusion write |
| APDS.DIAGNOSE | step | 90 | error_handler | reported->RETURN_ISSUES | none | stop | A validation, lookup, dependency or design rule returns a failure |
| RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Return classified issues and a safe next action without retrying or mutating setup |
