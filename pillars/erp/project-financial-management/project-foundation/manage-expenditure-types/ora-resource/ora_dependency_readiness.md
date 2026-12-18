# Expenditure Type Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Native target/schema/current state | Obtain and inspect the owning task's completed read-only export evidence; prove new identity and preserve baseline |
| 2 | Existing category, revenue category, UOM, class and set | Resolve current target references without creating or modifying them |
| 3 | Cost-rate flag compatibility | Preserve CostRateFlag=Y for a compatible non-currency unit; no cost-rate schedule or costing context is required to create the type |
| 4 | Validated handoff | Enforce approved scope and dates, validate the native artifact, then use the loader's exact-action preview/approval |

Check the already resolved UOM code and normalized
flag. If `ResolvedUomCode=DOLLARS` and `CostRateFlag=Y`, return
`ETYPE.DEPENDENCIES` outcome `blocked` with the precise reason that Currency
cannot require a cost rate; ask the user to correct the flag. Do not request a
rate schedule for that incompatible combination, silently change Y to N, or
infer the canonical UOM code from an unresolved display name. Keep the same
currency invariant in DESIGN as a second check.

`CostRateFlag=Y` states that transactions using this type require a cost rate.
It does not select a schedule or require one to exist before type creation.
Do not ask for a schedule, reference-data set for a schedule, resource/job,
project or organization costing context solely because this flag is Y.
Downstream transaction costing resolves its own rates through its owning
workflow. Independently requested rate setup remains a separate task.
Legacy optional rate evidence may still be checked when explicitly supplied;
its absence never blocks this setup task.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ETYPE.NATIVE_READY | Current task schema and authoritative absence | Yes | Every create | Verify | Completed exact-target/task export receipts and original native packages | inspect_expenditure_type_native_evidence | An existing or uncertain identity must not become an importer update | Refresh missing or stale evidence through the owning export workflow | NativeSchema, BaselineDigest, AuthoritativeNameAbsent |
| ETYPE.UPDATE_READY | Current task schema and authoritative existing parent and child rows | Yes | Every update | Verify | Completed exact-target/task native export receipts and original native packages | inspect_expenditure_type_update_evidence | Bind the changes to exact current identities and retain evidence for readback | Obtain fresh complete evidence through the owning export workflow | NativeSchema, BaselineDigest, CurrentRows |
| ETYPE.REFS_READY | Current selected references | Yes | Every create | Verify | Current target read receipts | resolve_expenditure_type_references | Names alone do not prove selected references exist or are eligible | Resolve exact category/revenue/UOM/class/set; never fabricate prerequisite data | ReferenceReceipts and canonical selections |
| ETYPE.CURRENCY_RATE | Resolved currency/rate compatibility before rate inquiry | Yes | ResolvedUomCode=DOLLARS and CostRateFlag=Y | Blocked | Resolved canonical UOM and normalized flag | | An incompatible currency request cannot be repaired by finding a schedule | Explain that Currency cannot require a cost rate and request correction; never change the flag silently | Precise currency incompatibility reason |
| ETYPE.RATE_REQUIRED | Transaction cost-rate requirement | Conditional | CostRateFlag=Y and resolved UOM is compatible | Satisfied | Final normalized flag and canonical UOM | | The flag configures transaction costing behavior without a setup schedule association | Preserve Y and continue type creation without a rate inquiry | CostRateFlag=Y |
| ETYPE.NO_RATE | No rate prerequisite | Conditional | CostRateFlag=N | Satisfied | Final normalized flag | | The first happy path does not require rate setup | Continue without creating a schedule, rule or rate | CostRateFlag=N |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Native absence/schema, selected references and compatible flags are established for every parent | Declared read-only resolution allowed; prepare the requested new-parent batch |
| Blocked | A required input, reference or baseline remains unknown/conflicting, or currency/rate flags conflict | Hold preview/import; no prerequisite creation or fallback route |
| Held | A set replacement, another unsupported branch or an uncertain existing target is requested | Explain the specific limitation and preserve existing data |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ETYPE.DEPENDENCIES | step | 60 | resolve_dependency | satisfied->ETYPE.DESIGN;blocked->ETYPE.ISSUES | ETYPE.DEFAULTS | stop | Require verified baseline/references and compatible UOM/flags; Y and N require no rate-schedule setup |
