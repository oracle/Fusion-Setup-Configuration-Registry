# Shipping Method Schedules Errors and Execution Handoff

Task: Shipping Method Schedules (ORA_RCL_SHIPPING_METHOD_SCHEDULE). Authority: developer policies, repository workflow discipline, core.data-loader session protocol, and the two reviewed PDF sources indexed in ora_input_validation.md. Read-only GETs and lookups use core.fusion-api.rest-api-client as explicitly authorized; mutations remain Data Loader-owned. These resources author no mutation payload or direct mutation call.

## Execution Details

| Operation | Required Rule Outcome | Owning Execution Workflow |
|---|---|---|
| POST | Valid registered input, applicable carrier/method/UOM evidence, satisfied dependencies and design pass; no current-schedule uniqueness scan | Data Loader retained import session with explicit RestAction=POST and its later approval gate |
| PATCH | Exact current identity, applicable replacement references, supported concurrency if requested and omission-preserving design pass | Data Loader partial-update row with RestAction=PATCH and current supported keys |
| GET | Supported core REST read contract, exact single-record selection or complete scoped collection, and applicable design gates | core.fusion-api.rest-api-client through the declared reference_lookup nodes and documented schedule item/collection GET contract; no Data Loader import row |
| DELETE | Explicit deletion intent, exact current identity and applicable design/concurrency gates | Data Loader row with RestAction=DELETE and supported current keys; loader approval remains required |

For GET, completed lookup nodes return current requested records and completeness evidence. For mutations, the graph returns task-rule results only. Data Loader owns its prescribed captured source, validation preview, later contextual approval, in-memory payload generation and one submission attempt. Do not start a second process for an already validated session. Accepted initiation is not completed loading. Retrieve status and errors through the loader when requested. A readiness override does not create a missing adapter or permit an alternate executor.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing or unsupported action, identity or mapping | Classify input validation; report the affected field or row and request corrected source |
| Apply the developer's 2026-10-23 LeadTime and HH:MM clarification over contradictory PDF examples. For other schema or mapping conflicts, classify input validation or catalog mismatch, identify the exact issue and stop before conversion or preview |
| Unresolved registered schema or resource contract | Classify catalog mismatch for unsupported metadata or resource contracts, and input validation for a missing/conflicting required runtime binding. Report the exact affected field or role and request its evidence/mapping; retain the selected core REST read route |
| Executor violates the authorized read/mutation split | Classify catalog mismatch; permit only the selected core REST client for read-only requests and Data Loader for mutations; an override cannot authorize another route |
| Denied schedule or LOV access | Classify auth/authz; identify the applicable source-backed privilege and operation without assuming a job role grants current access; use the owning authentication recovery route only when selected |
| Transport or selected-environment failure | Classify transport/environment; report sanitized context and a safe next check |
| Fusion rejects a repeated tuple | Report the actual loader/Fusion result; preflight policy does not change server constraints; do not upsert, delete or retry automatically |
| Failed or partially successful load | Classify process failed; retain confirmed outcomes and errors and retrieve available logs through the loader's declared workflow |
| Requested polling times out | Classify process timeout; report environment, operation, task, request ID, last status, elapsed wait and next-check path |
| Captured source, mapping, action or environment changes | Cancel the retained session and validate fresh; do not rewrite captured input or reuse approval |
| Upload or initiation outcome is uncertain | Stop without replay; disclose only confirmed identifiers/outcomes and reconcile through the owning workflow |
| Durable output fails | Classify artifact persistence; do not claim successful persistence |
| Source provides no diagnostic message key | SERVICE-PDF page 6 leaves the message table blank; report actual sanitized loader/Fusion diagnostics instead of inventing source error codes |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Authoring source status | The supplied 26C PDF design exports establish task paths; 26D common REST documentation establishes generic metadata and paging contracts. Runtime metadata and access remain execution-time prerequisites, not claimed live verification |
| Authoring readiness | LeadTime and HH:MM rules are confirmed by the developer. Reference-field mappings are explicit verified runtime inputs, not unresolved static authoring placeholders. Report planner readiness separately from runtime evidence, privilege checks, applicable binding verification and mutation approval |
| Rule failure | Exact task identity, node/stage, failure class, sanitized evidence, missing contract or field, and safe next action |
| Loader validation preview | Only the loader's prescribed Business Object Validation Markdown and exact confirmation question |
| Accepted initiation | The loader acceptance report, distinguishing acceptance from completed loading |
| Durable diagnostic | Metadata-only status, stage, failure class, selected environment label, safe artifact references and next action; exclude records, payloads and credentials |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing applicable contract or evidence | No readiness-success claim, approval-ready preview or external execution |
| Required read contract unsupported or incomplete | No unapproved alternative endpoint, SQL, browser, sample-based record read or import-based GET. Use only the selected core REST route after its contracts and prerequisites pass |
| Test examples or screenshot values | No execution of their actions, reuse of their host/identifiers or copying of their dates and flags as approved data |
| Lost or expired loader session | No saved approval replay; validate and obtain approval in a fresh session |
| Ambiguous current target or unsupported concurrency | No arbitrary match, broader deletion or ignored precondition |
| Sensitive material | No credentials, tokens or private keys in the repository/project; no captured rows, source-file hashes, payloads or approval envelopes in durable task diagnostics |

## Rule ID Inventory

| Rule ID | Owner | Purpose |
|---|---|---|
| SMS.INPUT | ora_input_validation.md | Registered input and explicit mapping checks |
| SMS.LOOKUP_CONTRACT | ora_reference_lookups.md | Block missing contracts and incompatible executor without a read |
| SMS.LOOKUP_ACCESS | ora_reference_lookups.md | verify_shipping_schedule_access |
| SMS.LOOKUP_CURRENT | ora_reference_lookups.md | resolve_existing_shipping_schedule |
| SMS.LOOKUP_CARRIER | ora_reference_lookups.md | resolve_shipping_schedule_carrier |
| SMS.LOOKUP_METHOD | ora_reference_lookups.md | resolve_shipping_schedule_method |
| SMS.LOOKUP_UNITS | ora_reference_lookups.md | resolve_shipping_schedule_units |
| SMS.DEPENDENCIES | ora_dependency_readiness.md | Applicable dependency evidence |
| SMS.DESIGN | ora_design_enforcement.md | PDF-backed semantics and developer operation policies |
| SMS.GATE | ora_error_handling.md | Task-rule handoff gate |
| SMS.ERROR | ora_error_handling.md | Safe failure classification |
| SMS.RETURN_RULE_RESULTS | ora_error_handling.md | Return rule evidence without an execution claim |
| SMS.RETURN_ISSUES | ora_error_handling.md | Return issues and safe next action |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SMS.GATE | decision | 50 | execution_gate | ready->SMS.RETURN_RULE_RESULTS;blocked->SMS.ERROR | SMS.DESIGN | stop | Return GET values/completeness or mutation rule evidence only after applicable contracts pass; Data Loader owns mutation preview and submission |
| SMS.ERROR | step | 60 | error_handler | reported->SMS.RETURN_ISSUES | none | stop | Classify missing, conflicting, invalid or failed evidence and stop before retry |
| SMS.RETURN_RULE_RESULTS | terminal | 70 | terminal | none | SMS.GATE | continue | GET returns requested authoritative records and completeness evidence; mutations return validation evidence without a saved-change claim |
| SMS.RETURN_ISSUES | terminal | 80 | terminal | none | none | continue | Return actionable issues and safe resume context; no external operation |
