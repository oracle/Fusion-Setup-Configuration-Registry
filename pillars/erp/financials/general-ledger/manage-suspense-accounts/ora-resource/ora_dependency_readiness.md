# Manage Suspense Accounts Dependency Readiness

This is task-local dependency evaluation, not cross-task execution or permission
to create related setup. Resolver definitions belong only to the lookup resource.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Ledger and chart | Resolve eligible existing target ledger and matching chart |
| 2 | Journal source and category | Resolve existing exact business keys to internal identities and UI labels |
| 3 | Account structure and eligibility | Resolve physical mapping and an existing eligible combination; absence is unsupported within this skill |
| 4 | Existing suspense tuple | Resolve operation-aware collision/update identity from current affected-scope evidence |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|
| MSA.LEDGER | Existing ledger | Yes | Every create/update | Verify | Live ledger GET from declared resolver | find_suspense_ledger | Account belongs to ledger chart | Supply exact ledger name or identity | Ledger identity and target ChartOfAccountsId |
| MSA.CHART | Selected chart | Yes | Every create/update | Verify | Live chart GET using target ledger COA | resolve_suspense_chart | Chart number and instance ID are distinct | Reconcile explicit chart choice with target ledger | Enabled chart and StructureInstanceNumber/code |
| MSA.SOURCE | Existing source | Yes | Every create/update | Verify | Native source-key export receipt plus live source GET | find_suspense_source | CSV key differs from label/internal name | Resolve existing source; no implicit source creation | Source key/internal identity/display mapping |
| MSA.CATEGORY | Existing category | Yes | Every create/update | Verify | Native category-key export receipt plus live category GET | find_suspense_category | CSV key differs from label/internal name | Resolve existing category | Category key/internal identity/display mapping |
| MSA.ACCOUNT | Structure/eligible account | Yes | Every create/update | Verify | Native structure receipt and account Describe/GET including Reference3 | resolve_suspense_account | Require an existing eligible combination, Reference3 N and physical GL_BALANCING mapping | Missing combination returns UNSUPPORTED missing_existing_account_combination; no preview/import or unnamed preparation handoff | Existing CCID, physical vector and control result |
| MSA.ACCOUNT_ELIGIBILITY | Native suspense eligibility | Yes | Every account/context requiring eligibility validation | Verify | Fresh Oracle-native Search Results receipt from explicitly selected Assisted Account Eligibility procedure | verify_suspense_ui_eligibility | Oracle evaluates balancing in its native context; do not extract or guess GL_GLOBAL values | Missing/stale receipt returns MISSING for assisted acquisition and resume; no automatic browser fallback or import test | Passed native-search result bound to exact existing account/context |
| MSA.ROW | Existing affected tuples | Yes | Create collision or update/review | Verify | Native populated suspense task export/readback receipt | find_suspense_row | FSM matches alternate key and can update an existing row | Distinguish original identity from proposed values; retain scope limits | Original row, collision/no-change/change classification |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable lookup has one consistent eligible result; operation-specific match cardinality is satisfied | Read-only declared lookup only; no related setup creation |
| Missing | Required evidence, explicit source designation or resolved fact absent | Obtain evidence through selected workflow; no guessed endpoint |
| Conflict | Multiple identities, incompatible chart, create collision or invalid values | Stop; correct intent/evidence before preparation |

Enable Suspense and default suspense account belong to Specify Ledger Options.
They may be needed for posting readiness, but are not asserted as universal row
creation prerequisites. DFF validation and its metadata dependencies are not run.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | pass->MSA.APPLY_DEFAULTS;blocked->MSA.HANDLE_ERROR | MSA.CHECK_BASELINE | stop | Evaluate applicable dependencies from completed live and native-export evidence; no implicit related setup creation |
