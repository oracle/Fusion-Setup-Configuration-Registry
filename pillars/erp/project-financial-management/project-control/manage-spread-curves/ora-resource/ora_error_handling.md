# Manage Spread Curves: errors and handoff

Local preparation and validation perform no Fusion operation. Import can persist a subset before failure; no whole-package rollback is promised.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing business input during collection | Ask for the exact missing choice or present a concrete proposal for confirmation. Do not silently invent weights or lookup codes, or report an unavailable session |
| Template/baseline not yet acquired | Present exact task template/data export requests and obtain owning approvals, then acquire both through shared.setup-export.task-level-export. Waiting for export approval is an approval blocker, not an unavailable workflow |
| No task plan before preparation | Expected: finish local preparation and Core preflight first, then invoke public Task Hook data-load; never require a running process |
| Core preflight or task planning fails | Record the actual failed public command/stage, redacted error and known identifiers. Missing final ZIP, verified digest, task binding or required evidence blocks evaluation; never invent Core outputs or choose another importer |
| Invalid curve or total in a batch | Return each independently established issue with member, row or parentRow; block the entire package and preview. Do not silently drop a curve or submit a valid subset |
| Cross-parent ambiguity, orphan translation or differing update masks | Return BATCH_NAME_COLLISION, BATCH_ORPHAN or BATCH_COLUMN_MASK with affected member/row; correct or split packages before fresh validation |
| Shared reference failure | Report one cause with affected parentRows and owner implementation; dependent checks are Not assessed. Distinguish SCALE_EVIDENCE/LANGUAGE_EVIDENCE from successful SCALE_NO_MATCH/LANGUAGE_NO_MATCH, SCALE_AMBIGUOUS/LANGUAGE_AMBIGUOUS and proven LANGUAGE_INELIGIBLE; do not classify failed acquisition as invalid customer data |
| Declared runtime resolver/adapter actually missing, disabled or failed | Return blocked readiness with the actual contract/path/error and next action. A template/baseline not yet acquired or a task plan not yet obtained follows its declared earlier phase |
| Import row or processing errors | Retain original process, redacted log, affected rows and unchanged baseline; root commit does not prove every row succeeded; do not assume atomic rollback |
| Timeout or lost response | Reconcile original process and current state; no blind replacement submission |
| Uncertain optional clear or identity | Hold affected operation and preserve baseline |
| Business parent Description cannot be mapped | Block the package for missing/invalid parentDescriptionLanguage, nonexistent existing target translation or conflicting Description for the same parent/language. Obtain explicit installed language and correct original intent; normalize before capture, disclose the mapping and restart capture after changes |
| Direct native parent Description propagation unbound | Return PARENT_DESCRIPTION_HELD with owner implementation and catalog_mismatch; hold the whole package even if a matching translation Description is supplied. Prepare the business request through deterministic existing-language TL normalization instead; never infer importer locale or relax unrelated-language preservation |
| Independent parent Description is unexplained | For an existing parent with a requested TL Description change, block readback if its alias does not match an expected post-change Description from its baseline-compatible TL language set, or that set cannot be established. Other existing parent Descriptions require exact baseline preservation. Preserve exports and diagnostics; do not blanket-skip the field or replay the import |
| Rename or deletion | Hold native execution; UI knowledge does not authorize automated rename/delete |

Before classifying an export outcome as indeterminate, reconcile the approved invocation with existing project exports and the owning exporter log. Validate/reuse an already downloaded matching artifact or resume a known process through its result helper. Missing terminal output alone does not authorize a new export. Preserve redacted command/exit diagnostics when no usable evidence is found.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Bad field or package | Correct and revalidate |
| Catalog mismatch | Task schema or release differs | Reacquire exact selected task schema |
| Auth/authz | Authentication or privilege failure | Use owning core credential-safe recovery |
| Transport/environment | Target unavailable or response uncertain | Retain request identity and reconcile |
| Fusion API | Processing/row errors | Inspect retained errors and actual committed subset |
| Process failed | Terminal failed operation or row failure | Retain process/log and reconcile committed subset before repair |
| Process timeout | Wait limit reached | Report target, operation, TaskCode, process ID, last status, elapsed wait and resume path |
| Artifact persistence | Required artifacts cannot persist | Stop dependent side effect |
| Approval blocker | Required export approval pending/denied, import approval pending or held scope | For export present the exact target/task/request before acquisition; for import use core's later immutable preview and approval. Do not require a Data Loader preview before exporting |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Bind exact target, operation, every curve identity, changed/preserved fields, weights, dates, scale, translations and actual evaluated findings in public Task Hook build-data-load-preview. Display only core's current user-facing preview Markdown verbatim; do not invent another approval interaction |
| Result | Original process, terminal state, row errors, committed subset and independent parent/translation readback |
| Completion | Separate not-run, blocked, no effect, already matches and verified result; completed job alone is not PASS |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Uncertain submission | No replay or repair without reconciliation and owning approval |
| Missing contract | No fabricated endpoint, local authority, installed language, importer default or total-100 rule |
| Task handoff | No Fusion write or resource assignment from task-rule validation; core workflow owns processing, approvals, payloads, persistence and recovery |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SC.HANDOFF | step | 60 | execution_gate | handoff->SC.DONE;blocked->SC.ISSUES | SC.DESIGN | stop | Task Hook evaluation after prior rules passed with qualified evidence and task binding; pass evaluated ordered ruleResults and finalData.archiveSha256 to build-data-load-preview, then owning approval/archive verification |
| SC.DONE | terminal | 70 | terminal | none | SC.HANDOFF | stop | Return evaluated ordered ruleResults and final archive digest to public Task Hook preview creation; no write or business PASS implied |
| SC.ISSUES | terminal | 80 | terminal | none | none | stop | Evaluated Task Hook runtime failure; collection and acquisition pending actions use their declared earlier phases |
