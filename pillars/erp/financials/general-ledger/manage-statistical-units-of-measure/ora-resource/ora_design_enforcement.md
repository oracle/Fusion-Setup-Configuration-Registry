# Statistical units of measure design enforcement

Sources: [source boundaries](../SKILL.md#sources-and-evidence-boundaries), TABLE and BO.
The following FSCR safeguards derive from the documented composite key; they
are not claims about unobserved Oracle error messages or import upsert behavior.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Compare intended keys | Identify duplicate chart/account tuples across the complete input |
| 2 | Reconcile operation | Compare each tuple with authoritative existing state |
| 3 | Bound changes | Preserve the selected key and unrelated values on update |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Multiple input rows | Blocker | | The same resolved chart/account tuple occurs more than once, even with different units | Return the conflicting rows for resolution. Equal account text in different charts is a different documented key | No silent deduplication |
| Create | Blocker | find_statistical_uom_assignment | The exact key already exists or absence is not established | Report current-versus-intended values; obtain explicit update intent instead of silently overwriting | No automatic upsert |
| Update | Blocker | find_statistical_uom_assignment | Exact key missing, ambiguous, or baseline not authoritative | Resolve the baseline; do not create a missing row under update intent | No implicit create |
| Key change | Blocker | | A proposed update changes chart or account instead of unit/description | Treat it as different-key setup requiring separate intent and review | No implicit rename/delete |
| Related setup | Blocker | resolve_statistical_uom_account | Value is absent, exceeds the resolved value-set limit, is disabled/ineffective/summary, or authoritative chart membership is unresolved | Use an enabled effective detail value within its instance-specific natural-account set. This is a conservative FSCR safeguard, not a claim about native acceptance of ineligible accounts or a specific Oracle rejection message | No implicit dependency creation |
| Update with no differences | Information | find_statistical_uom_assignment | No blocked condition after exact baseline comparison | Report no change and avoid unnecessary load; equivalence requires complete supported comparison | No rewrite solely for normalization |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_statistical_uom_assignment | Create/update reconciliation | Exact-key current assignment or proven absence | ora_reference_lookups.md |
| resolve_statistical_uom_account | Eligibility gate | Chart-specific eligible natural-account value | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SUOM.DESIGN | step | 50 | design_enforcement | pass->SUOM.VALIDATION_GATE;fail->SUOM.RETURN_ISSUES | SUOM.DEFAULTS | stop | Enforce key, intent and bounded-update safeguards on all rows |
