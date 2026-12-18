# Burden Cost Base Type Design Enforcement

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCBT.DESIGN | step | 60 | design_enforcement | satisfied->PJFBCBT.EXECUTION_GATE;issues->PJFBCBT.ISSUES | PJFBCBT.DEFAULTS | stop | Every supported request; evaluate operation-applicable rules including review/export |

## Enforcement Order

### Full native snapshot drift gate

For FSM import, DESIGN and the owning pre-submission gate must reacquire the
complete native setup-data snapshot through shared.setup-export.task-level-export,
then invoke the task CLI scripts/verify_fsm_snapshot.py against the preparation
baseline. Require snapshot_matches across every parent/child cell and schema,
not only requested targets. Repeat immediately before approval through the
installed owning Data Loader workflow. Record actual export process IDs, target, task,
timestamps and hashes. Any added/removed/changed row, including an unrelated
retained Description or audit value, blocks the whole submission. Cancel before
upload and rebuild a new original candidate from a fresh independent baseline
and business requests; do not modify captured ZIPs. Serialize coordinator writes
and hold known competing external writers through submission; no atomic server
lock is implied. This task-owned CLI performs offline comparison only and never
imports or calls framework Python functions. Follow the owning workflows/Codex
directives for exports, validation, preview, approval and submission.

For prepare_create only, after current lookups and business defaulting, construct
the original package, including any explicit supported existing-code description
updates, with scripts/prepare_fsm.py and then inspect the
entire package. No candidate is required before this point. Require the
baseline, independent live parent/code evidence and business-to-native/default
provenance before proceeding; helper success alone cannot satisfy this node.

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Task scope | Confirm fixed parent PJF_COST_BASE_TYPE and supported operation |
| 2 | Current state | Require applicable lookup evidence; export needs only its task/catalog route preflight |
| 3 | Protected data | Apply the operation-specific predefined-code rule below; read-only review and unchanged package rows remain allowed |
| 4 | Effective delta | Resolve business numeric conversion against current metadata and the released exact business profile before original ZIP/PATCH construction; merge partial deltas and check resulting dates |
| 5 | Preview readiness | Validate complete request/package delta; hand off for preview before asking for approval |

For ordinary business updates, call resolve_pjf_business_update after current
parent/code reads and before preview. For explicit parent-update, code lookup
is not applicable; call resolve_pjf_parent_update against current parent and
writable deployed metadata. A parent-update never relaxes code-update identity
or parent protections. For context requests, require the separate
resolve_pjf_lookup_context_values result and preserve global/omitted values;
do not route them through the global-only DFF resolver.

For a changed default-view Meaning, use the complete body-projection acquisition
in ora_reference_lookups.md. Require one global projection, complete per-code
translations, exact selected translations/current state and collision checks.
Repeat the whole acquisition and local preparation immediately before the single
owning code PATCH; block snapshot/projection/payload drift. No body language code
is an inferred HTTP header or permission for named-language/translation mutation.
Read all selected translations after writing and verify the actual fallback
propagation against requested and preserved values in the returned bodies.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Review, REST mutation, import | Blocker | resolve_pjf_cost_base_type | Parent is absent or differs from PJF_COST_BASE_TYPE | Stop; this task never manages lookup-type lifecycle | No |
| Mutation of a protected value | Blocker | find_pjf_cost_base_type_code | A delta targets INDIRECT COST or OTHER outside the OTHER Enabled-only Apps Common maintenance exception | Preserve the row; read-only review and unchanged native baseline rows are allowed. The exception requires exact code OTHER and a business field set containing only enabled, resolved by resolve_pjf_business_update. Both disabling and re-enabling are eligible; all other fields, mixed requests, DFF/context changes and native FSM deltas remain protected | Only the stated ordinary-update exception; no override flag |
| Create, including new import row | Blocker | find_pjf_cost_base_type_code | Exact code exists or request implies upsert | Return current state and require explicit Update | No implicit conversion |
| Update/disable/end-date, including changed import row | Blocker | find_pjf_cost_base_type_code | Code absent, protected under the operation-specific rule, or delta changes LookupCode/parent/unsupported fields | Require a valid existing code and allowed delta; the OTHER exception applies only to Apps Common ordinary Enabled-only maintenance, never native FSM | No LookupCode identifier rename or implicit parent mutation |
| Changed default-view Meaning | Blocker | resolve_pjf_business_update | Missing or ambiguous complete body projection, stale selected identity/translation evidence, or exact proposed name already belongs to another code | Resolve one current default-view identity and reject collisions before preview; unchanged name is a no-op | No guessed locale or automatic replacement label |
| Effective row dates on create/update/import | Blocker | | Resulting EndDateActive is earlier than StartDateActive after merging supplied values with unchanged current dates; unknown existing dates prevent comparison | Compare normalized calendar dates; omitted PATCH fields retain current values, explicit cleared dates require supported null/blank semantics from owning route | No silent rewrite |
| FSM import | Blocker | inspect_pjf_cost_base_type_package | Any package inspection check fails or an import row lacks required current-state evidence | Correct candidate/baseline and revalidate every delta before preview | No silent rewrite |
| DFF value update | Blocker | resolve_pjf_lookup_dff_values | Metadata, exact child, value-set validation or protected/current-code check fails; no supported storage/transport mapping | Keep the whole affected DFF request blocked; distinguish unknown metadata from invalid value; never truncate or invent defaults | No silent rewrite |
| FSM request containing DFF values | Blocker | | This task's native package has no DFF value columns | Return unsupported_native_dff; explain the separate existing-code DFF workflow without silently choosing it | No automatic fallback |
| Combined ordinary and DFF mutation | Blocker | | Request assumes atomicity across a code mutation and separate DFF PATCH, or execution continues after either result is uncertain | Disclose separate actions and approvals; verify the first before proposing the second; report partial outcomes | No implicit combined transaction |
| Any mutation handoff | Blocker | | Preview, catalog match, test evidence, or upload is treated as approval or verified success | Complete owning capability preview and approval; verify each changed code after execution | No duplicate/bypass route |
| Review/export planning | Blocker | | Planning result is reported as a completed external export or includes an implicit write | Report only verified reads or route readiness; export execution belongs to its selected skill | No implicit execution |
| Explicit optional-field clear through Apps Common | Blocker | resolve_pjf_business_update | Clear intent is absent, field is outside the input allow-list, metadata is incompatible, or omission/null is misinterpreted as clear | Preserve omitted values; disclose old/new state and require exact post-write readback | No inferred clears or FSM substitution |
| Fractional business sequence | Blocker | resolve_pjf_sequence_normalization | Original business token, exact derivation or fresh native metadata is missing | Resolve the released business numeric profile before original construction; retain original lexeme, derived integer and fresh metadata authority | No captured ZIP rewrite |
| Parent metadata update | Blocker | resolve_pjf_parent_update | Request is not explicit parent-update, changes unlisted fields, lacks intended business values, reference evidence or current writable metadata | Limit delta to Meaning/Description/resolved ModuleId/validated RestAccessSecured; preserve all children, identity and omissions; apply the Parent maintenance and saved-state verification security gate below | No generic parent mutation |
| Context/conditional text update | Blocker | resolve_pjf_lookup_context_values | Missing metadata, unknown constraints/defaults or required values, or populated previous-context data would be lost | Resolve exact deployed labels/subtypes/value sets and preserve omitted/global data | No guessed context or silent data loss |
| Translation mutation | Blocker | | Deployed translation item has no supported mutation action | Return unsupported_translation_mutation_method; service review remains read only | No inferred PATCH from attribute flags |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_pjf_cost_base_type | Review, REST mutation, import; not export planning | Exact parent identity and state | ora_reference_lookups.md |
| find_pjf_cost_base_type_code | Specific-code review, REST mutation, each import delta | Exact current row or confirmed absence | ora_reference_lookups.md |
| inspect_pjf_cost_base_type_package | Import only | Native archive identity, complete delta, unchanged baseline rows, fingerprint | ora_reference_lookups.md |
| resolve_pjf_lookup_dff_values | Nonempty DFF value update | Metadata-bound minimal PATCH and value/default/reference provenance | ora_reference_lookups.md |
| resolve_pjf_business_update | Ordinary business update including explicit optional-field clear | Bound current/metadata evidence, effective delta and explicit field-specific clear intent | ora_reference_lookups.md |
| resolve_pjf_sequence_normalization | Fractional business sequence before original create/update construction | Original numeric lexeme, fresh native integer metadata and disclosed exact business derivation | ora_reference_lookups.md |
| resolve_pjf_parent_update | Explicit parent-update | Bound parent/metadata, conditional taxonomy resolution and minimal supported delta | ora_reference_lookups.md |
| resolve_pjf_lookup_context_values | Explicit context or contextual text update | Bound context LOV/subtype/current/value-set evidence, preserved global values and no old-context data loss | ora_reference_lookups.md |

## Ordinary maintenance verification

Preview the helper's minimal delta, matched code, current values, clear intent
and verification plan. Re-read immediately before the single authorized PATCH;
drift invalidates the preview. Verify exact GET and applicable native export.
Distinguish native REST null, native CSV blank and customer omission.
The task CLI prepare_update.py --input <original-input> --after <actual-GET-capture>
checks the requested delta and preserved fields, including JSON types. It returns
verified_code_get_only; independent native export and related-record preservation
remain checks owned by the supervising workflow.
The maintenance clear profile applies only to the selected Apps Common route. Native FSM
blank-update clear semantics remain unverified and
must not be inferred. Blank Description on a new create is a separate valid case.

## Parent maintenance and saved-state verification

Read the full current parent and deployed standardLookups/describe through
Apps Common and the standard client. Preserve all omitted values. Before the
one approved PATCH, re-read parent for drift. A no-op has no method/endpoint.
Use the standard client for parent PATCH; BOSS is only the Module read authority.

Run the helper with --after <actual-parent-GET-capture> to verify requested and
omitted parent values (server audit update fields excepted). Its result is
verified_parent_get_only, never complete parent/child verification. Separately
compare complete child collections and an independent native task export;
retain Module business label/native ID and requested security choice/native code.
If security prevents required GET/export readback, report the concrete blocker;
never use a screen inspection as fallback. Success receipts alone do not prove
saved state.
Never mutate an existing protected parent just to obtain acceptance evidence.

Require fresh parent describe with the requested attribute uniquely writable
and item PATCH advertised. No defaults, nulls or native-code input are inferred.
An actual security delta returns security_approval_required=true. Show old/new
choice and access impact in the exact preview. Changing security may expose
data or prevent generic REST readback; obtain specific security authorization
and applicable privileges at the owning gate. Preparation grants no approval.
Do not weaken security, change privileges or replay a write to recover readback.

## Context maintenance verification

The minimal DFF PATCH is a separately previewed operation from ordinary fields.
Preserve global and omitted values. Re-read exact code and DFF before the one
authorized write. Verify own DFF GET against the resolved context, conditional
property metadata, supplied values and preserved global values. FSM has no DFF/context
columns and cannot prove this path. DFF definition or deployment changes are outside this value-update workflow.

## Verified no-change requests

After current-state and field validation, an empty effective delta returns
no_change_local_only with empty payload, null method/endpoint, no pending
approval and execution_authorized false. DESIGN selects satisfied, then
EXECUTION_GATE selects review_complete and ends at REVIEW_COMPLETE. Retain the
request/read evidence and unchanged values; do not preview or issue PATCH.

Prepared clears and numeric derivations are not saved-state success. Verify every
requested field and preserved omitted value after the owning single write.
For DFF requests preserve the original request and baseline; do not clear data,
switch away from populated old context values or proceed with a partial field set.
