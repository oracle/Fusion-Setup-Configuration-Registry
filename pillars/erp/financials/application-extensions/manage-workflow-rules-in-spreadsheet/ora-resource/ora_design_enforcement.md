# SRC design enforcement

Sources: [complete-replacement contract](../references/steps/select-context.md), [workbook review](../references/steps/workbook-review.md), and [native export](../references/steps/workbook-to-zip.md). These are the task's supplied design and approval requirements; product-specific policy meaning remains in the selected profile's reference set.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Replacement scope | Establish the complete desired rules and explain the effect of omissions |
| 2 | Semantic coverage | Resolve unsupported or ambiguous policy requirements before native import |
| 3 | Business review | Present independently verified populated workbook and stop for explicit content acceptance |
| 4 | Deployment consent | Bind upfront target-specific replacement authorization and final workbook acceptance to the immutable ZIP and declared operations; do not add a second prompt for unchanged scope |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Policy or prepared ZIP supplied | Blocker | | Input describes only a change rather than complete desired configuration | Obtain complete configuration; never fill omissions by retrieving existing rules | No automatic policy completion |
| Interpreting product policy | Blocker | | Policy meaning is ambiguous or unsupported by the selected template/adapter | Resolve with product guidance and user; never silently drop a condition or recipient | Only explicit correction |
| Assisted export/deployment preparation | Blocker | | Workbook is unverified, not presented, or lacks current hash-bound content acceptance | Show the exact saved workbook and business summary, then stop for acceptance | No inferred acceptance from import success |
| Deployment | Blocker | | Target, ZIP, supplied rules or declared operations differ from approved scope | Revalidate and obtain target-specific deployment approval | No automatic scope expansion |
| Seeded workbook use | Blocker | | Editing or exporting directly from the immutable bundled seed | Use a fresh project export working copy | Create a new copy; never overwrite seed |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRC.DESIGN | step | 50 | design_enforcement | accepted->SRC.GATE;blocked->SRC.ERROR | SRC.DEPENDENCIES | stop | Apply the design gates required before advancing the selected stage |
