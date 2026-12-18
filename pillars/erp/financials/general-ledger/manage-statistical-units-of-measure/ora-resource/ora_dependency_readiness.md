# Statistical units of measure dependency readiness

Sources: [source boundaries](../SKILL.md#sources-and-evidence-boundaries), TABLE, BO and COA.
Lookup mechanics are owned only by ora_reference_lookups.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Selected chart | Resolve the explicit chart and preserve both structure-instance and chart identities |
| 2 | Natural account | Resolve the exact account within that chart; confirm target eligibility |
| 3 | Existing assignment | Establish presence or absence by both key fields before selecting create/update |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SUOM.COA | Chart of accounts | Yes | Every assignment | Verify | Fusion chart LOV | resolve_statistical_uom_chart | The chart is part of the assignment key | Supply a chart identity; resolve conflicts rather than choosing a first match | Chart identity and enabled evidence |
| SUOM.ACCOUNT | Natural account value | Yes | Every assignment | Verify | Fusion KFF, segment-label and value-set GET chain | resolve_statistical_uom_account | Account text alone does not establish chart membership or eligibility | Complete the verified account lookup; route missing account setup to its owning skill | Eligible account identity |
| SUOM.EXISTING | Assignment baseline | Yes | Every create or update | Verify | Successful complete exact-key BOSS read is sufficient without watermark or freshness proof; completed native task export only after recorded BOSS failure; receipt-derived state only when explicitly accepted | find_statistical_uom_assignment | Unit is not the unique key; intent must agree with current state | Accept complete zero as absence; never infer absence from failure or update by unit name alone | Existing row and current values or accepted absence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | All authoritative reference and baseline checks passed | Read-only lookups complete; mutation only through downstream Data Loader gates |
| Blocked | Missing/ambiguous reference, conflicting evidence, failed BOSS check without an accepted fallback, or undocumented lookup | No dependent load; report the precise gap; missing BOSS watermark alone is not a blocker |
| Related setup missing | Chart/account is proven absent | Separate owning setup workflow with its own scope and approvals; no implicit dependency creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SUOM.DEPENDENCIES | step | 30 | resolve_dependency | pass->SUOM.DEFAULTS;fail->SUOM.RETURN_ISSUES | SUOM.LOOKUPS | stop | Evaluate resolved dependency readiness without duplicating lookup mechanics |
