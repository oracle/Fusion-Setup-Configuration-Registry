# Manage Burden Cost Bases Design Enforcement

Source: Confluence draft 1 and subsequent user decisions in this task. Naming and report-order spacing are advisory only; pending SME recommendations cannot become mandatory gates.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and operation | Retain create/update/reconcile intent; reject duplicate explicit creation before merge; identical update/reconcile values may be no-op |
| 2 | Evidence | Consume exact type and baseline results; template-only data never proves absence |
| 3 | Value preservation | Confirm only supplied non-key changes and explicit optional clears differ; identity and all omitted fields remain preserved |
| 4 | Package handoff | Validate immutable native package and preview facts for owning Data Loader workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create/update preparation | Blocker | resolve_active_cost_base_type | Identity/read checks failed, verified target-date check proves inactivity, or bounded effectiveness lacks the required explicit deferral evidence | Accept verified effectiveness or documented effectiveness_deferred with a uniquely resolved native code and retained flag, bounds and warning; EnabledFlag N alone does not block. Do not auto-create or enable it | No automatic fix |
| Operation selection | Blocker | find_cost_base_in_fsm_baseline | Explicit create matches an existing key, explicit update has no match, identity is ambiguous, or baseline is unknown for create/update | Reject duplicate create even when identical; preserve desired-state reconciliation as separate intent. Unknown-state fallback is reconcile-only | No automatic intent switch or duplicate import |
| Omitted new start | Blocker | resolve_cost_base_create_start | Confirmed business IANA timezone or valid shared capture unavailable | Request missing context or an explicit date; resolve locally before source freeze | No implicit host timezone, copied manual date or UI-parity claim |
| Delete, rename or type change intent | Blocker | | Intent deletes a row or changes an existing composite key, even if the new key is absent | Return unsupported by user scope; exclude from supported lifecycle coverage. Description, StartDateActive, EndDateActive and ReportSortOrder updates remain supported | No UI/REST fallback or delete-and-create |
| Clearing intent | Blocker | find_cost_base_in_fsm_baseline | Unknown/incomplete baseline, ambiguous clear intent, conflicting populated value, or field outside Description and EndDateActive | Require explicit clear_fields context and materialize an empty cell in a full native row through the owning runbook's complete-row materialization after applying the defaulting resource. Preserve all omitted fields. An already-empty clear is no-op only when the whole row is unchanged. Verify saved clearing after import; no invented null marker or alternate route | Explicit optional clears only; no required-field or identity clearing |
| Existing empty optional value | Allow | | None when omitted value remains empty in the candidate | Carry existing empty description/end date forward; this is preservation, not clearing | No change required |
| Candidate archive | Blocker | inspect_cost_base_fsm_artifacts | Wrong native metadata, task, release, header, date representation, unknown additional delta, duplicate identity, or artifact drift | Keep native template metadata unchanged; require YYYY/MM/DD native dates consistent with target export evidence; include only validated changed rows; record immutable archive SHA-256 | New preparation attempt through owning workflow before preview; preserve failed/frozen original |
| Mixed batch | Blocker | | Requested row validation failed | Report per-row findings; do not silently discard invalid requested rows from approval scope | Correct rows or explicitly revise batch scope |
| Same name under different types | Warning | find_cost_base_in_fsm_baseline | No additional identity blocker when composite keys are distinct; native batch compatibility remains unestablished | Retain composite keys and all requested rows. Disclose the observed native uniqueness failure risk in candidate review and retain it in owning Task Hook facts without changing the prescribed Data Loader user preview. Do not silently split, rename, discard or replay; preserve native outcomes and reconcile partial saved state | No automatic compatibility workaround |
| Export found no records | Allow | inspect_cost_base_fsm_artifacts | Available export is invalid | Header-only completed setup-data CSV permits creates with verified empty baseline | No template-only substitution |
| Data export cannot be downloaded | Blocker | resolve_cost_base_export_fallback | Explicit create/update requires verified identity state; reconcile may continue only with recorded fallback and all other gates passed | For reconcile disclose unknown state and possible existing-row effects; explicit create/update holds with PJFBCB.BASELINE_REQUIRED | Reconcile fallback only; never infer insert-only behavior |
| Advisory naming/order | Advisory | | None | Prefer recognizable names and report order increments such as 10; zero remains valid | User may decline |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_active_cost_base_type | Every candidate identity | Native type code and effective/enabled evidence | ora_reference_lookups.md |
| find_cost_base_in_fsm_baseline | Create/update/no-op classification | Existing row, confirmed absence or unknown-state fallback per key | ora_reference_lookups.md |
| resolve_cost_base_create_start | New row with omitted start | Confirmed business timezone/shared capture provenance or an explicit supplied date | ora_reference_lookups.md |
| resolve_cost_base_export_fallback | Data export cannot be downloaded | Attempt evidence, unavailable baseline status and authorized create-candidate basis | ora_reference_lookups.md |
| inspect_cost_base_fsm_artifacts | Package preparation/validation | Native schema, task/target/release and baseline verification | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCB.DESIGN | step | 80 | design_enforcement | passed->PJFBCB.HANDOFF;issues->PJFBCB.ERROR | PJFBCB.DEPENDENCIES | stop | Enforce retained operation intent and verified new-start provenance; only permitted updates/reconciliation may be no-op; retain complete changed-row set |
