# Labor Costing Rule Error Handling


## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid local input | Return all named field issues and submitted=false; allow corrected proposal without implying dependency validation |
| New-rule start-date default unresolved | Return proposal-held when authorized workflow date or business-timezone context is unavailable or stale. Ask for that context or an explicit From Date. Malformed or contradictory supplied context follows ora_input_validation.md and returns input issues. Do not claim a default was applied, query an undeclared database clock or guess a laptop date |
| Blank or mismatched start date in captured source | Report the actual source-correction issue. Do not default or edit captured data through Task Hook results. Stop that load and prepare the concrete date under ora_defaulting_rules.md before fresh validation and approval through the owning Data Loader workflow. Native full-header blank StartDateActive has been observed to fail with FND_CMN_REQ_ATTRIB_API_SERV |
| Name-based reference not prevalidated | Preserve expenditure-type, multiplier and BU names and record name_validation=deferred_to_fusion; retain multiplier_validation=deferred_to_fusion for that field. Do not report removed name-only lookups as blockers or claim reference eligibility passed. Keep actual conversion and execution holds visible |
| Fusion rejects a supplied reference name | Return the actual row/process error, supplied reference value, parent rule and affected source row when available. Preserve successful and uncertain rows separately. Do not replace a name, invent an ID or automatically retry. A corrected input requires a newly reviewed submission |
| Project/task conversion or derived task number unresolved | Ask only for missing/corrected business names or parent context. Report the exact conversion failure, preserve the row, and never request an internal ID or project/task number, synthesize a number or choose the first match. The removed BU/name-only validation is not a conversion prerequisite |
| Applicable reference/route incomplete | Return proposal-held and exact unresolved references/contracts for affected rows; unused child resolvers do not block parent-only creates and removed name-only lookups do not block any create. Preserve unrelated valid rows for review |
| Single or bulk new-rule create requested | Prepare all selected parent, mapping and default rows in one native ZIP after fresh absence checks, required conversions and package validation. Delegate to the installed Data Loader workflow for final-artifact Task Hook evaluation, its verbatim preview and contextual approval; do not impose a parent-count cap or separate bulk-test flag |
| Multiple defaults under one new rule | Return proposal-held with the observed native integration gap before package/session/submission. The documented child schema represents this valid UI request; a controlled candidate with correct rows failed PJF_OCR_INVALID_ATTR_PROJ and produced no saved parent or children. Do not identify a failing child or deployed-code cause from that parent-level error alone. Retain each row, no split/reorder workaround, browser repair or retry; a supported correction and target regression evidence must precede scope expansion |
| Unsupported operation requested | Return unsupported-operation before defaults, lookups or preparation for any existing-rule/child update, append, clearing, rename, update no-op, delete, upsert or replay. No native package, loader session or mutation; approval cannot supply a missing contract |
| Target or verification prerequisites absent | Stop the dependent handoff until the active project/Run Book target, required privileges, baseline, conversions and independent readback/reconciliation plan are established. Do not substitute developer environment properties or invent a cleanup route |
| Prior result unknown or partial | Preserve existing receipt, request/process ID, error details and last state; reconcile before any retry, never duplicate a write |
| Persistence failure | Stop before submission; redact secrets and customer-sensitive values from diagnostic output |
| Bulk row-level failure | Return status and issues for every source row and parent identity. Block invalid rows and their dependent children; retain valid unrelated rows for local review/preview. Do not silently drop failures, split into per-rule imports to bypass a hold, or label the original batch complete |
| Bulk package-wide failure | Target identity, metadata, source integrity or selected-versus-prepared count failure blocks the selected package. Preserve row-level results and report the shared failure; do not submit |
| Bulk partial or uncertain result | Preserve the single ZIP checksum, receipts and row/process errors; reconcile every requested parent and child. One ZIP does not imply rollback of successful rows or authorize a whole-batch replay |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing required fields, invalid dates, orphan/duplicate keys or malformed native source | Return all affected row issues; correct the input before a new preview |
| catalog_or_metadata_mismatch | Wrong task, unsupported operation, ambiguous catalog selection or incompatible native metadata | Preserve source and report the exact mismatch or unsupported scope; no alternate execution route |
| auth_expired_or_invalid / authorization_or_privilege | Selected core service reports expired authentication or insufficient access | Delegate the declared bounded authentication handling to core; retain redacted diagnostics and stop if access remains unavailable |
| transport_or_environment / fusion_api_error | Failed conversion/export read, environment mismatch or real Fusion row/process rejection | Preserve endpoint/status and ECID when supplied, affected row and recommended action; no guessed value or automatic write retry |
| process_timeout / process_failed | Status helper reports timeout, incomplete or failed final process | Preserve request/process IDs, last state and process log/status evidence; delegate status limits to core and reconcile before any resubmission |
| artifact_persistence / approval_blocker | Required project evidence cannot be persisted or the owning loader lacks current approval | Stop before the dependent side effect; preserve safe diagnostics and obtain the missing prerequisite through its owning workflow |

Durable failures use status, stage, failure_class, message, recommended_action, environment, artifact_refs and external identifiers under the declared project workspace. Preserve successful units and an errors array for partial failures; redact credentials, tokens, private keys and sensitive payloads. Core owns transport, authentication, status timeouts and loader approval mechanics; this task must not implement a replacement.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Local result | Input issues, concrete proposed values, original presence states, each applied client default and its date/timezone provenance, and dependency-unverified status. Review resolved From Dates before the owning loader's final preview without altering that preview's required Markdown |
| Execution hold | Name contracts missing for each affected operation and source row. Do not require unused child or update/delete/repeat semantics for new creates; do not claim import success before final process evidence and independent readback |
| Task review and runtime approval | Return row-level issues and the intended complete selection during task review. Delegate final-artifact validation, target/artifact integrity, required framework artifact persistence, final preview presentation and approval to the installed core.data-loader workflow. The pillar must not import framework implementations, invoke Task Validator directly or construct approval state. Do not add a pillar approval question or alter required Markdown. A requested revised load needs fresh preparation, validation, preview and approval; editing original source alone cannot alter intact approved bytes. Missing/altered approved artifacts or context mismatch blocks submission |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Outside the declared core.data-loader route or with unresolved selected-row holds | No import, ESS submission, direct CRUD, dependency creation or rollback mutation |
| Planner readiness override | No resolver guessing or mutation permission |
| Lost response | No retry without reconciliation and the owning Data Loader retry authorization |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCR.GATE | decision | 6 | execution_gate | held->LCR.HELD;prepared->LCR.PREPARED | LCR.DESIGN | stop | Only selected new-rule creates can reach preparation after applicable gates; no update handoff exists |
| LCR.HELD | terminal | 7 | terminal | none | LCR.GATE | stop | Return proposal-held with named missing prerequisites or unsupported-operation reasons; submitted=false; never imported-success |
| LCR.ISSUES | terminal | 8 | terminal | none | none | stop | Return named issues or unresolved contracts and, for a batch, every row's validation status with valid unrelated rows retained for local review; submitted=false |
| LCR.PREPARED | terminal | 9 | terminal | none | LCR.GATE | stop | Return create-prepared with one native ZIP, complete selected conditional parent/child set, default/presence provenance and readback plan; submitted=false until the owning Data Loader executes after its approval |
| LCR.UNSUPPORTED | terminal | 10 | terminal | none | LCR.INPUT | stop | Return unsupported-operation for any existing-state write or update no-op; no lookup, package, loader handoff or mutation |
