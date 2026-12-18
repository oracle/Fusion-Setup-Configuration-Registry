# Action Control Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Framework target and exact task | Resolve the selected target and PJF_MANAGE_ACTION_CONTROLS; no remembered environment or alternate task |
| 2 | Existing source and delivered action | Verify both exact reference identities before matching their rule periods; this task does not create either prerequisite |
| 3 | Current native schema and complete rule state | Owning workflows obtain the intended-target template and explicitly authorized complete data export; validate original task/release/member/header evidence |
| 4 | Business and native readiness | Resolve To Date intent; evaluate identity, ordering, uniqueness, baseline/batch overlap, preservation and the declared native profile; a failed check holds that run |
| 5 | Owning loader handoff | Only a fully validated immutable native package enters the current core.data-loader workflow with its Task Hook, preview and approval controls |
| 6 | Requested independent verification | After authorized initiation, return immediately as the loader requires. For later explicitly requested results, use owner status/diagnostics and independently authorized task export; compare each saved rule and protected baseline |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| mac_source | Existing Source Application | Yes | Every row | Verify | Completed MAC.SOURCE_LOOKUP standard lookup PJF_PM_PRODUCT_CODE REST evidence from the selected target and current validation cycle | resolve_mac_source_application | Restrictions are scoped by a source already verified by the upfront REST node | Supply code or exact displayed meaning. A missing prerequisite belongs to its owning source task; no creation occurs here | Verified PmProductCode and source identity/status evidence |
| mac_action | Supported delivered Action | Yes | Every row | Verify | Packaged references/native-contract.json delivered enumeration; target ID resolution owned by native FSM | resolve_mac_delivered_action | Delivered codes are protected constants; native import resolves the environment-specific alternate key | Select a supported code or exact description; do not supply a surrogate ID. Target identity validation is deferred to native FSM and verified through saved state | Canonical code/description, N field-value flag and identity-validation owner |
| mac_schema | Fresh native schema and deployment compatibility | Yes | Native generation or validation | Verify | Current exact-target template and baseline via shared.setup-export.task-level-export; packaged physical profile | resolve_mac_native_schema | Matching task/target/release, member/header/type checks prevent cross-environment or incompatible preparation | Acquire completed originals; the task inspects them without rewriting metadata or accepting a structural mismatch | Verified originals/hashes/release; YYYY/MM/DD date mapping; exact 19-cell preservation/new-row mapping |
| mac_baseline | Complete existing rule periods | Yes | Add, validate, same-key update, end-date, reopen and repeat detection | Lookup | Explicitly authorized exact-target complete task data export via shared.setup-export.task-level-export | resolve_mac_current_rules | Absence, uniqueness, overlap and preservation require historical/future/open-ended rows | Authorize the owning setup-data read when needed; an unavailable read leaves dependent checks Not assessed | CompleteRuleBaseline, BeforeRule, match counts, intervals and protected cells |
| mac_result | Independent saved state | Conditional | Later explicitly requested verification after an authorized import | Verify | Fresh explicitly authorized exact-task data export, plus status/row diagnostics from the owning Data Loader workflow | resolve_mac_saved_state | Initiation or a batch status alone is insufficient to prove requested state | Request results/verification separately; unresolved effects must be reconciled before correction | Per-row saved-state results and preservation differences |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Complete current target evidence proves the exact required identity or state | Use only declared owner reads; no prerequisite creation |
| Lookup | A declared supported read can resolve the supplied business identity | Read only under its owning workflow and authorization |
| Blocked | Current artifacts fail the declared profile, reference is ambiguous/missing or evidence is failed/incomplete | No mutation; explain exact owner and missing evidence |
| Not assessed | A required upstream reference/baseline failed | No dependent match, overlap or preservation pass; continue only independent checks |
| Not applicable | A separately requested result-verification stage has not been reached | Do not run readback or status merely because an initiation was accepted |

No financial plan type, period profile or spread curve dependency is introduced by the inherited native reference columns. Business-effect testing additionally needs an explicitly authorized representative financial-enabled imported project; this task does not create or change project transactions for validation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAC.DEPENDENCIES | step | 30 | resolve_dependency | ready->MAC.BASELINE_RESULT;issues->MAC.ERROR | MAC.DEFAULTS | stop | Establish declared reference/schema/baseline dependencies and acquisition authorization; record technical gaps without inventing prerequisite creation or treating supplied values as target authority |
