# Costing Descriptive Flexfield Design Enforcement

## Enforcement Order

The Controlled FSM/API Test Contract is the exception to the general FSM
import hold below. Its concrete nonproduction approval and explicit FSM
impact-uncertainty acceptance are mandatory. The standalone deployment API
uses the user-confirmed exact application/code contract with verified configured state, privileges and action-time approval; missing actual prerequisites hold that operation. Normal concrete preview/approval remains required. UI descriptions below document product behavior and are not
FSCR execution routes. Browser configuration, deployment and transaction
mutations are not selected as FSCR runtime routes.

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Exact scope | Confirm task target, Application PJC registration, exact parent and branch before evaluating any change |
| 2 | Dependencies and field/presence rules | Apply input rules, current baseline, conditional dependencies and documented defaults |
| 3 | Runtime route selection | Select the confirmed targeted API or explicitly approved controlled nonproduction FSM test; hold unsupported operations and missing prerequisites only |
| 4 | Concrete approval | Bind API approval to the exact target/payload; additionally bind FSM approval to the immutable checksum and disclosed import-impact uncertainty |
| 5 | Stage completion | Verify configuration and deployment independently; retain unresolved FSM impact as separate limitations |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| The task filters Application PJC. | Mandatory |  | Keep the exact costing parent identity: reject a request that violates the required behavior | Use the flexfield’s own registered ApplicationId and DescriptiveFlexfieldCode. Do not infer the identifier from the task registration or an illustrative sample. | No silent correction; any approved value change needs a new preview |
| A requested segment belongs to one of these branches. | Mandatory |  | Separate global, discriminator and context-sensitive branches: reject a request that violates the required behavior | Use Global Data Elements for global segments; Context Data Element plus Context Segment for the discriminator; the selected user context for context-sensitive segments. Do not create reserved contexts as normal context rows. | No silent correction; any approved value change needs a new preview |
| A native import candidate is assembled. | Mandatory |  | Require complete package ancestry and mandatory parent values before preview: reject missing, mismatched or duplicate ancestors, missing/invalid parent Name or Delimiter, and native/composite-key column-order mismatch in the finished ZIP | At CDFF.DESIGN apply Prepared Archive Ancestry Validation in ora_input_validation.md to the exact archive; retain row counts, ancestor matches and SHA-256. A parent in Fusion or a header-only CSV does not satisfy this gate. | No automatic correction; prepare a corrected immutable candidate and revalidate |
| A request changes a segment column or parent registration. | Mandatory |  | Preserve registered storage: reject a request that violates the required behavior | Do not silently move storage or create a database column. ColumnName is creation-time configuration and must be verified against the registration. | No silent correction; any approved value change needs a new preview |
| Setup data export is requested. | Mandatory |  | Respect export eligibility: reject a request that violates the required behavior | Only deployed or sandboxed standard descriptive flexfields are eligible in the task export. CSV excludes protected flexfields, protected contexts and seeded labels; absence in CSV is not proof that they do not exist. | No silent correction; any approved value change needs a new preview |
| A user expects every registration or generated field in CSV. | Mandatory |  | Do not equate CSV with full XML migration: reject a request that violates the required behavior | CSV omits noneditable/generated content and excludes value set export. Preserve the native task metadata and use separately verified dependencies. | No silent correction; any approved value change needs a new preview |
| A new column is proposed or PJC protection applicability changes. | Mandatory | find_costing_flexfield_assignments | Hold allocation when applicable assignment/protection coverage is unresolved or a source conflict exists | Count every returned protected/disabled assignment, preserve source evidence and apply only a current target/release-bound coverage contract. No-protected applicability is conditional and never a REST filter. | No skipped lookup, guessed column or blanket protected-row exclusion |
| An FSM/CSV import is proposed. | Mandatory |  | Account for broad import-triggered deployment: reject a request that violates the required behavior | Import invokes patch deployment without a list of imported keys. It can select ready flexfields across provisioned applications and unmapped application branches, including key flexfields. A subsequent code-pattern query can expand the set beyond those candidates. Hold this route unless its full affected set can be enumerated and accommodated; a package containing one flexfield does not limit deployment to that record. | No silent correction; any approved value change needs a new preview |
| An import reports completion. | Mandatory |  | Verify deployment independently: reject a request that violates the required behavior | Deployment errors may be logged separately from the import outcome. A patch deployment error can retain a ready status while recording error details. Inspect persisted status, error and deployment date for each qualified effective deployment identity. The controlled FSM exception verifies requested/preserved configuration separately and retains unknown broader impact Unverified; it cannot claim overall end-to-end success. Import completion or a ready status is insufficient proof. | No silent correction; any approved value change needs a new preview |
| A cross-segment validator is evaluated. | Mandatory |  | Runtime Groovy validation switch: reject a request that violates the required behavior | FND_FLEX_GROOVY_VALIDATION set to N as a system override disables validation. Otherwise the current request setting is reused when present; the profile value N disables it and other or absent profile values enable it. A profile-read error follows the enabled fallback. Disabled validation bypasses the predicate; enabled validation requires Boolean true. Do not equate this runtime switch with the UI expression-builder availability gate. | No silent correction; any approved value change needs a new preview |
| The deployment-status endpoint returns a missing-request error. | Mandatory |  | Interpret deployment status in its route: reject a request that violates the required behavior | This endpoint reads the status of a deployment submitted through its associated API. A missing request record is not proof that the flexfield configuration is absent or that a separate import-triggered deployment failed. Read the persisted flexfield state independently. | No silent correction; any approved value change needs a new preview |
| A standalone deployment is proposed for one ApplicationId and DescriptiveFlexfieldCode. | Mandatory |  | Reject a mismatched target, observed conflict, failed/unverified configured state, uncertain prior operation, insufficient privilege or missing concrete approval | Use the user-confirmed common exact application/code API contract and record api_target_scope_source=user_confirmation. No full environment or cross-enterprise inventory, new column/value-set lookup, import ZIP or FSM impact acceptance is required for API-only deployment. This targeting basis is not independent implementation proof; retain actual returned target/status/validation/error evidence. | Changed target/payload requires renewed approval; no automatic retry |
| Outcome is unknown, partially successful or unchanged. | Mandatory |  | Prevent blind repeats: reject a request that violates the required behavior | Reconcile execution and actual business state first. Identical verified state is a proposed no-op; differing state requires a new preview and approval. No automatic resubmission policy is approved. | No silent correction; any approved value change needs a new preview |
| A later record fails during import. | Mandatory |  | Reconcile partial persistence: reject a request that violates the required behavior | The loading path is non-atomic: it loads a parent and its children before checking the commit threshold. Earlier committed groups can remain. Compare every requested parent and child after failure; do not report complete rollback merely because a later group failed. | No silent correction; any approved value change needs a new preview |
| Import encounters an alternate-key conflict on configured names, prompts or sequence numbers. | Mandatory |  | Inspect resolved name and order conflicts: reject a request that violates the required behavior | The importer can attempt conflict resolution on the incoming row: append a numbered suffix to text or add the attempt number to numeric values. Successful resolution is logged as a warning. Verify exact stored values; do not treat import success as proof that every supplied name or display order was retained. | No silent correction; any approved value change needs a new preview |
| A request removes a context, segment or field value. | Mandatory |  | Distinguish clearing from deletion: reject a request that violates the required behavior | A supplied blank cell clears a nullable attribute; omitted columns preserve existing values. The native task package has no delete directive and omitted rows do not delete. UI deletion has dependency checks: a context with segments or usages cannot be deleted; referenced labels or segments cannot be removed. Seeded labels are excluded from customer CSV updates. | No silent correction; any approved value change needs a new preview |

Persisted defaults, validation and import behavior remain in scope.

Sandbox persistence boundary: an edit in a branched flexfields repository first requests a copy from mainline for the selected ApplicationId and DescriptiveFlexfieldCode into the active flexfields sandbox. A missing or mainline target sandbox, or missing source branch, fails. If that exact flexfield is already recorded as copied, the initial check succeeds without copying again. The copy includes its definitions, translations, contexts, validators, segments, labels and parameters, plus any matching extensible-flexfield context/page associations; it excludes usage registrations and does not create a new registered flexfield. Mainline deployment, sandbox deployment and publishing a sandbox are distinct outcomes. No publish operation is selected.

Sandbox partial persistence: copying commits each table separately in an independent transaction, then commits the completed-copy record. A later edit failure does not roll back earlier copy commits. A concurrent completed copy discovered by the inner recheck returns a failure rather than normal success; stop and reconcile instead of assuming the requested edit succeeded. These effects require exact sandbox and flexfield state checks before any retry.

Sandbox failure recovery: an ordinary copy error rolls back only current uncommitted work, then attempts cleanup for the same ApplicationId and DescriptiveFlexfieldCode. For a target sandbox identifier starting with USB, cleanup replaces any prior backup for that identity and moves partial rows to a backup branch whose identifier replaces USB with 0; other sandbox identifiers delete the partial target rows. Cleanup commits per table and can itself fail. A protected-data guard error ORA-20605 is rethrown immediately, bypassing the normal cleanup or its remaining steps. The normal backup path resets temporary merge routing after cleanup; that reset is not guaranteed after the immediate guard-error exit. Preserve diagnostics, stop normal continuation, and have the sandbox/platform owner reconcile the active and backup state before an approved recovery. Never claim all-or-nothing rollback or replay automatically.

Evaluation order: confirm target and PJC scope; read exact current identity; resolve branch; verify columns, value sets and reporting dependencies; validate supplied values and defaults; build a difference preview; bind approval to the exact target, operation and package; execute once through the owning adapter; reconcile import status; verify deployment and business state. A missing prerequisite or unresolved contract takes precedence over a proposed no-op or advisory practice.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_costing_flexfield_assignments | Before new column allocation or when PJC protection applicability changes | Exact owner/context assignments, source conflicts, paging and applicable coverage findings | ora_reference_lookups.md |

## Selected-Change Preparation and Completion Gates

Apply the input, default, dependency and reference rules for the selected
parent, context, discriminator, segment, label or validator change. Resolve
registration and value-set definitions when the change requires them. For a
new column allocation, distinguish registered storage, exported assignments,
excluded/protected coverage and verified availability. Missing applicable
coverage holds dependent ZIP preparation; a positive example, empty branch
or ready registry does not waive it. A pending business blueprint may state
what remains unresolved.

The Controlled FSM/API Test Contract applies to a valid supported task change
on its resolved exact owner in an explicitly approved nonproduction test.
Preserve all branch-specific native rules and the unchanged owning execution routes. This policy does not prove
production import isolation. Missing task semantics or a public execution
contract blocks the affected operation; lack of inspection of a generic
platform parser or serializer implementation alone does not add a task gate.
It also does not waive actual archive validation or saved-state verification.

Configuration needs terminal native FSM results, reviewed warning/process
logs and a fresh independently completed saved-state export verifying requested
and preserved values. DataLoader SUCCESS alone is insufficient; requested-row
skips, unresolved warnings or comparison differences prevent success. Deployment needs its actual persisted state and diagnostics.

## Advisory Practice

| Situation | Recommendation | Boundary |
|---|---|---|
| Before-state comparison practice | Retain exact current differences and a before-state export to aid reconciliation | Advisory only; declining the practice never waives required current-state verification, identity, dependencies or authorization |
| Analytics need is unknown | Clarify transaction entry, reporting, or both | Hold only the dependent reporting branch; do not turn unrelated missing customer choices into broad blockers |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CDFF.DESIGN | decision | 6 | design_enforcement | read_only->CDFF.READ_GATE;controlled_test->CDFF.TEST_GATE;api_deploy->CDFF.TEST_GATE;configuration_held->CDFF.HOLD_GATE;invalid->CDFF.ISSUES | CDFF.DEPENDENCIES | stop | For an FSM candidate execute Prepared Archive Ancestry Validation in ora_input_validation.md on the finished ZIP before preview; missing/mismatched/duplicate ancestors, invalid required parent values or column-order mismatch return invalid. Select the controlled FSM test, exact-target API deployment or read-only inspection; archive ancestry is Not Applicable to read-only/API-only branches; hold only missing actual prerequisites; no UI writes |

## Standalone API Targeting Contract

Use the user-confirmed exact application/code deployment contract consistently
with the Project Control and Project Standard Cost Collection DFF skills. Record
`api_target_scope_source=user_confirmation`. This is a declared execution
contract, not independent source verification, a complete environment inventory
or proof of a live result. No new effective-set resolver is selected or invented.

At CDFF.DESIGN, select `api_deploy` only for the exact independently verified
configured owner with no observed conflicting target or uncertain prior result.
CDFF.TEST_GATE requires effective privileges and the Common workflow's concrete
environment/endpoint/immutable-payload approval immediately before its POST.
Missing identity/state, failed reads, known conflicts or missing approval block
the operation. Submit once through the unchanged Common route and reconcile
its diagnostics plus the target's persisted deployment state before success.

A complete environment/cross-enterprise inventory and FSM automatic-impact
acceptance are not API-only prerequisites. Do not claim universal isolation
from this contract or exact-owner readback. Keep production FSM impact holds
and controlled nonproduction FSM uncertainty acceptance unchanged. An FSM-only
run records the separate API branch Not Applicable and does not submit it.
