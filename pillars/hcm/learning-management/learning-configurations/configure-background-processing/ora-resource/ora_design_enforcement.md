# Configuration design checks

Evaluate this task's partition against the effective configuration: current baseline plus the requested delta.
Unchanged legacy settings are not automatically repaired. Apply
[dependent-value and server-effect rules](../../references/configuration-semantics.md)
to the selected groups, including expected clearing after disabling a feature.

Apply [availability and intake](../../references/availability-and-intake.md). Exclude Configure Evaluation and server-owned manager prerequisite evaluation type changes. Offer every remaining cataloged property as editable; validate live types, lookup codes, references and dependent values.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Run-as configuration enabled or active identity changed | Error | | Effective configuration has no uniquely verified eligible person or required execution privileges | Resolve current person and access evidence | No role grants |
| Immediate processing disabled | Warning | | Deferred work needs a later manual/scheduled operation; lack of schedule authorization alone does not block the setting save | Explain Process Learning Records Expansion, Process User Access, or Process Learning Catalog Items only for the verified selected family | No implicit schedule |
| Concurrency change | Error | | Nonintegral or nonpositive count, or outside current field-specific limits | Validate the exact workload and mapping; do not transfer legacy UI bounds to differently named fields | No automatic tuning |
| eLearning UI or bulk video/other content concurrency | Error | | Video count outside 1..5 or other content count outside 1..50 | Use documented content-specific limits and current metadata | No automatic clamping |
| Video transcoding, cover-art or package concurrency | Error | | Transcoding outside 1..5, cover-art/package outside 1..50 or index outside 1..20 | Validate exact attribute and current target support | No automatic clamping |
| Every update | Error | | A sibling field is unknown or cannot be assigned to its owning partition; sibling validation is required at the subsequent coordinated node | Keep task ownership and combine only validated deltas | No silent expansion |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCB.DESIGN | step | 3 | design_enforcement | pass->LCB.COORDINATE;fail->RETURN_ISSUES | LCB.REFERENCES | stop | Selected configuration update |
