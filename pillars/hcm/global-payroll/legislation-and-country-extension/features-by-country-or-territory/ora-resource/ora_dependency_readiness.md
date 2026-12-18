# Features by Country or Territory Dependency Readiness

Evaluate dependency evidence for the invoking runbook's selected phase after
the applicable resolvers in ora_reference_lookups.md have run. This file owns
prerequisite readiness, not lookup requests, defaults, business-policy decisions,
or an independent execution route.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Active workflow and environment | The router/runbook selects the task, operation, and phase. Search requires the declared read route, environment identity, applicable read privileges, and catalog checks. Write preparation additionally requires the governing core.data-loader source, destination, artifact, and approval-requirement checks; submission approval follows final validation |
| 2 | Legislation resolution | Resolve requested names/codes and retain candidate groups, canonical names, and codes before existence decisions or territory-specific option resolution |
| 3 | Complete initial current-state evidence | Use the applicable main resolver once during preparation to retrieve the exact explicitly named targets, required business fields and completeness evidence. Required pages are one logical read; do not add a later concurrency reread |
| 4 | Applicable option and presentation evidence | Resolve requested criteria and current/display options through their authoritative LOVs. AddressStyleAllRestVO supplies per-Legislation defaults; AddressStyleRestVO with fixed US supplies available overrides. The developer has supplied both roles; do not invent a further territory-specific validity resolver |
| 5 | Task business rules | Evaluate defaults in ora_defaulting_rules.md and scope, branch, eligibility, preservation, no-op, and open-decision gates in ora_design_enforcement.md |
| 6 | Deployed registration and template | Before a write, core.data-loader must establish that the exact registered BO, current template, item identifiers, and required internal surrogate derivation support the intended operation |
| 7 | Final immutable artifact | The runbook/core.data-loader produces the artifact using the established profile, completes Task Hook validation, then follows the authoritative approval and submission boundary |
| 8 | Later verification evidence | When the workflow selects verification, use submitted identities, approved desired values, preserved baseline, actual loader results, and complete post-read evidence |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| legislation_identity | Resolved Legislation candidates | Conditional | Names/codes are requested for Search, details, Create, Update, Delete, UPSERT, or available-to-Create selection | Lookup | Current Fusion Legislation LOV | resolve_legislation_by_exact_value | A display alias is not the target identity | Supply the intended name/code context; unresolved candidate decisions belong to design enforcement | Canonical TerritoryCode and TerritoryShortName with candidate/completeness evidence |
| configured_records | Initial configuration set or separately selected Search/verification evidence | Conditional | Main Search, details, initial write existence classification, available-to-Create listing or separate post-operation verification is selected; final artifact validation consumes the initial preparation evidence | Lookup | Complete Fusion primary-collection read for the selected Search/preparation/verification activity | find_features_by_criteria | Existence and exact identity require complete successful evidence; final validation does not create a second record-check requirement | Preserve the original complete preparation read for write planning/validation; unknown outcomes remain unknown and cannot be refreshed automatically merely to approach approval | ApplicationId, LegislationCode, territory identity, required initial business attributes and completeness |
| feature_indicator_display | SeededStatus evidence for the three feature indicators | Yes for full Search results | The configured-record Search display model requires Human Resources, Payroll Interface, and Payroll | Lookup | Exact current Fusion Main Search record and developer-confirmed D10 formulas | find_features_by_criteria | Complete SeededStatus evidence supports the approved indicators independently of the currently selected extension | Consume the record already read for this phase; preserve known null and unavailable data as distinct states. Keep raw SeededStatus internal | Present string or explicit-null SeededStatus for the confirmed response mappings; complete record/read evidence |
| selected_extension | Selected Extension option and Meaning | Conditional | A requested Search/write option, actual/default extension label or no-op comparison requires resolution | Lookup | Fusion Selected Extension LOV with the developer's confirmed PER/PAY/HRY input, read/write and option-comparison policy | resolve_selected_extension | Keep the normalized read/comparison option, intended internal write value and exact baseline separate | Users never select null. Known initial null and PER resolve to PER for the confirmed comparison; consume write construction from ora_defaulting_rules.md without overwriting omitted values | Resolved option code and Meaning, original value state and complete comparison evidence |
| address_style_search | Fixed US Address Style available choices and labels | Conditional | Search criterion resolution, a supplied Create/Update/UPSERT override, or actual stored-style presentation requires the LOV | Lookup | Current Fusion AddressStyleRestVO in fixed US context, declared by the developer as the available-option authority | resolve_address_style_search | US is the constant finder context for available choices, not a replacement target Legislation or the default source | Keep pTerritoryCode fixed at US for all targets; accept overrides only after authoritative option resolution | Resolved or complete available style code/name choices and fixed context |
| address_style_target | Address Style default per Legislation | Conditional | Global default discovery, target-default context, or applicable Create/Update/UPSERT default preparation is selected | Lookup | Current Fusion AddressStyleAllRestVO with the developer-confirmed default and territory-fallback policy | resolve_all_address_styles | A complete response establishes the target default from specific territory rows or ALL fallback | Retain the actual resolved territory and consume the exact/fallback default. Default application and omission policy belong to ora_defaulting_rules.md; explicit alternatives use the fixed-US LOV | Complete style default associations, unambiguous target default code/name, actual target territory, and exact or fallback provenance |
| address_validation | Address Validation code and Meaning | Conditional | A supplied, current, or default Yes/No value requires validation/presentation | Lookup | Current Fusion YES_NO common lookup | resolve_address_validation_value | The user-facing value must resolve through authoritative lookup evidence | Supply the intended option; preserve its internal code separately | AddressValidation code and Meaning |
| deployed_bo | Current registered BO and template | Yes for writes | Create, Update, Delete, or UPSERT reaches core.data-loader preflight | Blocked | The governing core.data-loader live metadata/template validation result; not a historical ZIP or HAR | | The source requires the deployed registration and current template before loading | Have the selected core.data-loader step validate registration. Block only while required proof is absent or mismatched; never repair metadata automatically | Exact registered BO identity, compatible current profile metadata, validation outcome |
| surrogate_derivation | Internal LegislationApplicationKey derivation | Yes for PATCH | Update or an existing UPSERT branch reaches loader preflight | Blocked | Deployed surrogate user-key registration checked by the governing core.data-loader workflow | | The task supplies ApplicationId and LegislationCode while the deployed BO resolves its surrogate | Require the recorded derivation to be deployed and compatible. A historical successful fixture is not current deployment proof | Matching registered user keys, internal item-key derivation readiness, or diagnostic blocker |
| verification_context | Submitted plan and baseline | Yes for verification | Later business verification is explicitly selected by the active workflow | Blocked | The invoking workflow's approved submitted plan, retained baseline, actual processing results, and current resolver evidence | find_features_by_criteria | Verification cannot infer requested values or prior success from a record count | Obtain missing plan/baseline/result evidence; do not replace unavailable values with defaults | Per-target action, desired/preserved values, processing outcome, and post-read comparison evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable dependency evidence exists, is complete, and matches the current phase/environment | Continue through declared task rules; no mutation is implied |
| Lookup | An applicable live value or current state must be resolved | Only the named read-only resolver selected by the active workflow |
| Blocked | Required evidence, contract, deployed registration, or current identity is absent, ambiguous, incomplete, or mismatched | Stop the dependent action and return the exact missing evidence or decision |
| Not applicable | The dependency is unnecessary for this operation/phase | Skip without synthesizing values or invoking unrelated APIs |

The Blocked registration and verification rows are runtime prerequisite gates.
They are satisfied only by the corresponding successful evidence; they do not
assert that any particular deployment is currently broken or grant permission
to discover it outside the selected workflow. The 2026-10-13 developer answers
resolve D01's option-level comparison, D02's default/available-option roles,
D07's initial-check-only policy, D08's predefined Update and D09's explicit
named write scope. Final artifact validation consumes the initial read evidence;
it does not add another configuration-record check.

## Registered BO Contract

| Property | Source Contract | Boundary |
|---|---|---|
| Business Object | FeaturesByTerritoryOrCountry | Resolve the exact deployed registration through core.data-loader |
| Create row action | POST | The DAT data-row operation is MERGE; explicit RestAction selects the intended action |
| Update row action | PATCH | Existing identity is retained; no automatic backend UPSERT is inferred |
| Delete row action | DELETE | The task uses the minimal key profile after eligibility checks |
| Item identifier order | ApplicationId, LegislationCode | Use the exact existing record's values, not the Create ApplicationId constant for all existing rows |
| Configured item path | /payrollFeaturesByTerritoryOrCountry/<ApplicationId>,<LegislationCode> | Registration documentation only; not a direct REST write route |
| Internal surrogate | LegislationApplicationKey | Preserve BO metadata and derivation; omit from task DAT input |
| Surrogate user keys | ApplicationId and LegislationCode | Registered bind names must match the attributes exactly |
| DAT profiles | DELETE-KEYS, UPDATE-OPTIONS, FULL-CREATE-MIXED | Exact column/shape contracts are owned by ora_input_validation.md |
| Write executor | core.data-loader through the task's routed workflow | No direct REST mutation, database query, alternate loader, or automatic registration change |

## Internal Derivation Evidence

The supplied source records this working registration query. It is metadata
evidence for the BO owner, never SQL to execute during task runtime.

```sql
SELECT TO_CHAR(APPLICATION_ID) || ',' || LEGISLATION_CODE
FROM PAY_INSTALLED_LEGISLATIONS
WHERE APPLICATION_ID = :ApplicationId
  AND LEGISLATION_CODE = :LegislationCode
```

| Evidence | Established Fact | Remaining Limit |
|---|---|---|
| Source E09 | Recorded PATCH succeeded after configuring the surrogate user-key derivation | Current deployment and any template-exclusion change still require their own evidence |
| Source E04 and supplied Delete ZIPs | The tested Delete profile omits the derived surrogate input | Does not establish other BOs' Delete behavior |
| Supplied seven operation ZIPs | Packaged profiles match source E02-E07 | Does not establish current metadata, privilege, atomicity, or post-load state |
| Proposed template cleanup D03/T05 | Display/template omission is distinct from BO metadata and payload exclusion | No registration flag or physical template is changed by resource authoring |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FBCT.RESOLVE_DEPENDENCIES | step | 30 | resolve_dependency | ready->FBCT.APPLY_DEFAULTS;blocked->FBCT.HANDLE_ISSUES | FBCT.RESOLVE_REFERENCES | stop | Evaluate only the dependencies required for the selected phase from declared resolver and workflow evidence |
