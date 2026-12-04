# Manage Shipping Zones Error Handling

## Scope

The registered error-handler node classifies unresolved input representations returned by the task input checks. It is part of validation before Data Loader handoff.

The Data Loader Recovery Guidance sections are diagnostic reference material for the existing Data Loader status and recovery workflow. They are outside the validation graph and do not provide another graph entry point or execute after an import automatically. Data Loader and Fusion retain ownership of import validation, execution, monitoring and recovery.

## Error Situations

| Situation | What Should Happen |
|---|---|
| The input node returns unresolved for an unsupported representation or transformation | Identify the affected concept and the requested conversion. State the supported physical FSM field or record representation from the input contract and the correction needed. Do not guess a value, resolve an identity through an undeclared lookup or perform an external operation. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | SHIPZONE.CHECK_INPUT_REPRESENTATION returns unresolved | Disclose the unsupported representation or transformation and the supported physical input required, then return RETURN_ISSUES. |

## Data Loader Recovery Guidance

Apply this reference material only when the selected Data Loader status or recovery workflow returns a diagnostic. These rows are not additional validation nodes or automatic post-import actions.

| Situation | What Should Happen |
|---|---|
| Fusion or the governed validator reports a zone-type or boundary problem | Identify ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE and the affected field; distinguish GeographyType from GeographyTypeName and boundary descriptors. For a boundary-reference failure, inspect the target master geography and the boundary name, type, effectivity and hierarchy descriptors used by FSM resolution. A populated LimitedByGeographyId is replaced through that resolution; supplying a target ID alone or clearing the ID is not a repair. Follow FSM Boundary Resolution in the input contract. Do not invent an ID or derive a type code from its label. |
| Fusion or the governed validator reports a zone/identifier mismatch | Identify HZ_GEOGRAPHIES_ZONE or ORA_HZ_GEO_ZONE_IDENTIFIER and the reported linkage field. Explain that identifiers use parent-qualified zone columns; disclose a sanitized row reference without customer values. Do not silently repair parent keys or assume name and code are interchangeable. |
| A geography association fails or resolves to an unintended geography | Identify ORA_HZ_GEO_RELATIONSHIP and the reported subject/object context. Distinguish SHIPPING and MASTER_REF subject/object context and the reported relationship direction. Request intended geography context; do not select the first matching name, fabricate a reverse relationship or replace all usage fields with SHIPPING. |
| A geography-level relationship type is rejected | Distinguish SubjectType=zone type, ObjectType=geography level and RelationshipType=SHIPPING. Enabled relationships use Status=A; inactivating an existing definition uses Status=I, not N. Preserve the reported diagnostic and let Fusion enforce the relationship definition. |
| A range fails | Identify ORA_HZ_GEOGRAPHY_RANGE, its endpoint fields and separate master/zone context in the diagnostic. Do not infer inclusivity, endpoint ordering, membership expansion or a replacement geography from the presence of range rows. |
| A zone or association date change is rejected | Preserve the rejected input and target diagnostic, including HZ_GEO_ZONE_START_DATE or HZ_GEO_ZONE_START_DATE_ALL_GEO when returned. Request the intended effective date and relevant zone or geography effectivity; do not silently substitute a different date in an import file. |
| A status, flag or date value is rejected | Preserve the original diagnostic and field name. Do not treat Y/N, A, F/B, P/C or timestamp examples as complete accepted domains or defaults. Request supported physical input; do not convert friendly aliases or fill blank dates unless the transformation is defined by the applicable input contract. |
| The shared/core workflow reports a task-scope or package mismatch | Return the selected task code and reported mismatch. Retain the supplied FSM CSV/XML structure for diagnosis; do not rebuild metadata, drop members or bypass the declared route. |
| The executor reports a partial success, failed process or polling timeout | Preserve successful work and the executor's redacted status, stage, last status, elapsed wait, external identifiers when permitted, diagnostic references and next-check path in the active project. Do not automatically replay an import or claim rollback. |
| Input requests an automatic conversion outside the physical FSM contract | Return the requested transformation and the supported physical fields from the input contract. Do not substitute browser automation, direct REST, an inferred lookup, an unspecified default or a guessed field mapping. |

## Data Loader Recovery Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | The governed validator reports unsupported input or unresolved friendly representation | Return the reported field and requested correction; do not duplicate backend enforcement locally. |
| catalog mismatch | Requested task/scope differs from the selected FSM task | Return WSH_MANAGE_SHIPPING_ZONES and the discrepancy for workflow correction. |
| auth/authz | Shared/core reports an authentication or privilege failure | Delegate recovery to that workflow; do not log credentials or start a task-local login. |
| transport/environment | Shared/core reports connectivity or environment mismatch | Preserve the selected environment context in approved diagnostics and stop for its declared recovery path. |
| Fusion API | The delegated import/status request fails at the Fusion interface | Preserve redacted executor diagnostics; no direct API fallback. |
| process timeout | The executor exhausts its polling window | Return its last status and next-check path; do not reinitiate the import. |
| process failed | The executor reports a failed or partially successful job | Preserve its errors and successful work, retrieve logs through the selected workflow when available, and reconcile before an approved retry. |
| artifact persistence | The selected workflow cannot retain an export or diagnostic in the project workspace | Stop before claiming durable evidence exists; report the permitted destination and recovery action. |
| approval blocker | Required executor preview/approval is absent or stale | Stop before mutation and resume the declared Data Loader approval workflow; do not introduce a second task-local approval mechanism. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Issue disclosure | Exact task code/name, failure class, stage, affected CSV and column when known, sanitized row or artifact reference, status and one safe next action. |
| Evidence persistence | Use the active project and executor's prescribed diagnostic record. Never copy source customer rows into reusable skill files or expose tokens, private keys, credentials or sensitive payloads. |
| Retry boundary | Data Loader owns import retries and reconciliation. This hook never refreshes tokens, uploads, initiates, polls or retries an external operation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SHIPZONE.CLASSIFY_ISSUE | step | 20 | error_handler | disclosed->RETURN_ISSUES | none | stop | Reached only when SHIPZONE.CHECK_INPUT_REPRESENTATION returns unresolved. Apply Error Situations and Error Classifications, disclose the input issue and return without external operations. Data Loader Recovery Guidance is outside this graph. |
| SHIPZONE.RETURN_INPUT_READY | terminal | 30 | terminal | none | SHIPZONE.CHECK_INPUT_REPRESENTATION | stop | The scoped input-representation checks passed; return to the caller without claiming import or target-data success. |
| RETURN_ISSUES | terminal | 40 | terminal | none | none | stop | An issue was disclosed; return the diagnostic and stop without external actions or retries. |
