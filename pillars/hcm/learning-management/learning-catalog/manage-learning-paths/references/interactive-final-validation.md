# Learning Path final validation in an interactive load

Use this contract for Learning Path creation, including business-intent requests
and multiple paths in one workbook. Business-intent intake and the editable
selection workbook remain unchanged. Core Data Loader owns conversion, the live
session, the exact preview, approval, payload generation and submission.

At `awaiting_task_rules`, retain `records` from that session's event in memory.
Use these captured values for task validation; do not reopen the workbook, use
native DAT/ZIP sources as a substitute, or construct a saved preflight envelope.
For this creation route, native-only sources remain unverified until a supported
captured-record adapter exists. Never persist records, capture fingerprints,
final approval proofs, previews or load payloads as recovery artifacts.

Apply [minimal loader columns](../ora-resource/ora_input_validation.md#minimal-loader-columns)
to every populated component in the capture. Inspect all `headers`, including
columns whose captured values are blank in every row; checking only dictionaries
filtered to nonempty values misses invalid METADATA attributes. Check business
headers against the canonical writable component and loader contracts, and
controls/import keys against their registered purpose. Reject unused optional
columns and unresolved runtime/template mismatches before passing the payload
check. Preserve requested clears and fields required by any row. A correction
requires cancellation and a new session with fresh validation and approval.

Before collecting fresh request-bound foundations, set each grouped request's
`capture_fingerprint = catalog_access.fingerprint(records)`. This in-memory
correlation value is not approval or a security capability. Retain the same
selected task, environment, principal, Run Book and source grouping. Remove
retired `preflight_envelope` and archive `artifact_sha256` inputs for this route.
A source or intent change requires a new session and fresh bound evidence.

For multiple paths, set `inputs.learning_path.PathImportKey` to each root's
captured import key, retain the exact title in `learningItemTitle`, and use
unique `row_id` values. Collect duplicate-title and other foundations separately
for every request. Validate the full captured graph, child association, writable
field/operation mapping, live option values and all applicable access/dependency
checks before attributing passed findings to their providers. A matching title
alone does not establish any of those checks.

The task-owned final proof in `evidence['foundations']['final_artifact']` keeps
its existing provider, source, binding, freshness, `checks_executed`,
`validation_result` and `blocking_findings` contract. Replace its archive digest
with the same `capture_fingerprint`. Its source must identify the actual
completed task validation; do not turn missing checks into passed flags.

Call the read-only assessment inside the trusted host's live session:

```python
report = catalog_preflight.assess(
    request, evidence, stage="final", captured_records=records)
# For a workbook containing multiple paths:
report = catalog_preflight.assess_batch(
    requests, evidence_by_row, stage="final", captured_records=records)
```

`learning_path_duplicate_check.validate_records` checks the exact capture
fingerprint, fresh duplicate evidence, captured shape and one selected root
POST with the checked title. Batch assessment also requires every captured root
create to be covered exactly once and rejects duplicate incoming titles.
Single-path assessment rejects additional roots unless a group key is supplied;
use batch assessment for the complete multi-path approval, never only one group.
These checks do not replace the graph, capability, identity or privilege checks.

For every captured new specialization section, verify the explicit
`activitySectionStatus=ORA_ACTIVE` against the current target lookup and
[section status mapping](section-status-source.md). Validate parent status and
completion/access fields separately; an Active section does not authorize parent
activation or satisfy a prerequisite. Existing-section rows must preserve their
status unless an independently supported lifecycle change is in scope. Include
the emitted section status in the expected post-load field comparison.

Only a successful internal validation report permits passed Task Hook results.
`execution_approval_ready` is the machine-readable result of these checks, not
an additional user approval or waiver. Resolve findings without asking the user
to approve validation; retain confirmed inputs and report any unresolved technical
mapping precisely. Follow the registry transitions and return one result per
planned resource. Then request Core's preview, present its Markdown unchanged
and retain the connection for the single exact-load approval. If Core already
holds a valid approval for that unchanged preview in the same session, consume
it without asking again. Do not generate a ZIP or DAT before approval, refresh
unchanged evidence after approval, submit directly, or reuse a lost session.

## Optional Evaluation capture

When Evaluation is requested, follow [its qualification and completion contract](evaluation-questionnaires.md).
Retain one fresh `foundations.evaluation` per PathImportKey. Final assessment
checks the exact `learnerFeedback` row against all approved values and import
linkage; missing, duplicate, changed or unrequested feedback blocks approval.
The captured import key must belong to exactly one captured path. Complete all
existing parent/child mapping checks separately. After loading, require the
contract's exact feedback readback before marking the whole path VERIFIED.

## Executable business workbook adapter

The [business workbook workflow](creation-validation.md) is wired into the existing
Learning import launcher. It reads the original friendly sheets from Core's source
snapshot and prepares canonical structured rows before Core's generic sheet-name
check. At awaiting_task_rules, send {"command":"rules"}; the adapter binds the live
capture, recollects current foundations, computes the real owner checks and passes
them to Core. Then send preview and, after exact contextual approval, approve on
the same process. No source reread, manual passed findings or runtime SQL evidence
is needed. Core still owns immutable preview state, serialization and every write.
