# Segment value security dependency readiness

Lookups execute only at their declared nodes. This file checks their completed
evidence and does not repeat the calls or create a missing dependency.

Authoring source: FSCR-Segment-Value-Security-Assignment.xlsx,
Inputs and CSV, rows 23–25; Lookups and evidence, rows 7–24. The assignment prerequisites below apply only to assignment requests.
Policy creation has its own dependencies. A missing dependency is reported to
the caller; it does not implicitly activate policy creation, user/role provisioning,
context creation or chart-of-accounts setup within this task.
The developer's later scope selects independent REST role validation and omits
policy-role association and user-role membership checks.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SVSA.DEPENDENCIES | step | 140 | resolve_dependency | passed->SVSA.RESULT;failed->SVSA.ERROR | SVSA.DESIGN | stop | Each row after lookup and design checks |
| SVSP.DEPENDENCIES | step | 300 | resolve_dependency | passed->SVSP.RESULT;failed->SVSA.ERROR | SVSP.DESIGN | stop | Policy creation; check completed applicable lookup evidence |
| SVSP.CONTEXT | step | 220 | resolve_dependency | passed->SVSP.VALUESET;not_applicable->SVSP.VALUESET;failed->SVSA.ERROR | SVSP.OPERATOR | stop | Policy creation; local resolve_policy_coa_context evidence check or not_applicable |
| SVSP.TREE | step | 260 | resolve_dependency | passed->SVSP.EXISTING;not_applicable->SVSP.EXISTING;failed->SVSA.ERROR | SVSP.VALUE | stop | Policy creation; local resolve_policy_hierarchy evidence check or not_applicable |

SVSP.CONTEXT and SVSP.TREE are local evidence gates. They apply only their
named metadata resolver, validate identity/freshness/query bindings and outcome,
and never make a DB or REST call. Their not_applicable result satisfies the
following prerequisite. SVSP.DEPENDENCIES only checks the completed results.

## Assignment Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Existing policy in target value set | Resolve policy existence and dates before end-date defaulting; this supplies no role input |
| 2 | Supplied role and user | Resolve each through its REST lookup; no policy-role comparison or membership lookup |
| 3 | Context object and assignment baseline | Resolve the requested context, then compare existing rows |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|
| svsa_policy | Existing policy/value-set pair | Yes | Assignment rows | Verify | Completed policy lookup evidence | resolve_assignment_policy | Assignment references an existing policy | Select a policy present in the fresh target export | PolicyName, ValueSetCode, policy dates |
| svsa_role | REST-valid assignment role | Yes | Assignment rows | Verify | Completed role lookup evidence | resolve_svs_role | Supplied role must resolve to one active REST identity | Correct an unknown or inactive role; provide its code when the name is ambiguous | RoleCommonName from REST RoleCode |
| svsa_user | Active user | Yes | Assignment rows | Verify | Completed user lookup evidence | resolve_assignment_user | A specific user receives the assignment | Provide an existing non-suspended user | Canonical UserName |
| svsa_bu | Business unit | Conditional | ORA_BU_ID and a specific value | Verify | Completed business-unit lookup evidence | resolve_business_unit | Context must exist | Provide one exact active business unit | Canonical SecContextValue |
| svsa_das | Data access set | Conditional | ORA_ACCESS_SET_ID and a specific value | Verify | Completed data-access-set lookup evidence | resolve_data_access_set | Context must exist | Provide one exact visible data access set | Canonical SecContextValue |
| svsa_book | Asset book | Conditional | ORA_BOOK_CONTROL_ID and a specific value | Verify | Completed asset-book lookup evidence | resolve_asset_book | Context must be effective | Provide one exact effective book code | Canonical SecContextValue |
| svsa_interco | Intercompany organization | Conditional | ORA_INTERCO_ORG_ID and a specific value | Verify | Completed intercompany lookup evidence | resolve_intercompany_organization | Context must be enabled | Provide one exact enabled organization | Canonical SecContextValue |
| svsa_baseline | Existing assignments | Yes | Assignment rows | Verify | Completed assignment-baseline lookup evidence | find_existing_assignment | Prevent collisions and implicit updates | Refresh target export if stale or incomplete | assignment_state |
| svsp_value_set | Existing secured independent character value set | Yes | Policy creation | Verify | Completed current-target REST evidence | resolve_policy_value_set | Conditions must address an existing supported value set | Supply a valid secured value set; do not enable it implicitly | ValueSetCode and format facts |
| svsp_role | Existing active role | Yes | Policy creation | Verify | Completed REST role evidence | resolve_svs_role | Map display name to RoleCommonName | Resolve ambiguity by explicit role code | RoleCommonName |
| svsp_context | CoA and segment relationship | Conditional | Policy creation with CoA/Segment context or missing ValueSetCode | Verify | Supplied verified same-target SQL evidence, locally checked at the metadata gate | resolve_policy_coa_context | Do not accept contradictory header context | Supply verified metadata from an authorized upstream route, or supply only an explicit value set when CoA context is not part of the request | ValueSetCode and context identity |
| svsp_operand | Exact account value | Conditional | EQUALTO, NOTEQUALTO or hierarchical policy | Verify | Completed REST value evidence | resolve_policy_operand | Verify operators that require a real value | Supply an enabled exact value | From value, dates and summary flag |
| svsp_tree | Exact value-set tree/version/parent | Conditional | Hierarchical policy | Verify | Supplied verified same-target SQL evidence, locally checked at the metadata gate | resolve_policy_hierarchy | Avoid wrong-tree, wrong-version or wrong-parent conditions | Supply verified upstream metadata and exact tree/version; do not treat a typed name as evidence | TreeCode, TreeVersionName and validation facts |
| svsp_baseline | Complete existing policy group | Yes | Policy creation | Verify | Complete target policies export | find_existing_policy_definition | Prevent accidental updates and incomplete duplicate detection | Refresh an incomplete or stale baseline | policy_state and grant state |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable lookup succeeded and its evidence belongs to this row and environment | No additional lookup or create |
| Not Applicable | The reached conditional resolver does not apply, including all-values assignment context or nonhierarchical policy requests | No |
| Blocked | Missing, ambiguous, inaccessible, stale or conflicting dependency evidence | No create; return the owning lookup issue |

Business-function enforcement and context data access affect effective user
access. Report project-recorded gaps and label unestablished evidence as not
verified; never record those prerequisites as satisfied from object existence.
These assignment identity lookups do not certify effective access or authorize
changing those configurations. Effective-access remediation is a separate
workflow, not an additional capability of these assignment resources.

The policy branch does not require a user or assignment context. It does not
automatically run when assignment policy lookup fails. A combined create-and-
assign request must verify the policy definition before the runbook starts
the assignment pass. Blank grant/status does not delay that pass; report grant
processing separately and apply the assignment resolver's remaining checks.
