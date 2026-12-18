# Community membership defaults

These defaults apply to Required and Voluntary membership criteria for Official
Communities, Topics and Categories.

| Input | Applied value |
| --- | --- |
| Evaluation omitted | Continuous |
| Continuous selected and withdrawal omitted | Yes |
| Once explicitly selected | Once; leave withdrawal blank |
| Continuous and Yes or No explicitly selected | Preserve both choices |

Continuous evaluation follows changes in the selected population. Withdrawal
controls whether members who leave that population are removed. Applied defaults
appear in the source-row notes and load preview. Empty optional rows do not create
membership requests. Explicit invalid combinations are reported for correction.

Manager User Group selection uses the separately supported one-time expansion
into individual Manager additions. Its omitted evaluation remains Once, with
blank withdrawal. Continuous evaluation and withdrawal are unavailable for that
operation.

## Execution

Send the resolved evaluation and withdrawal values through the existing
[membership workflow](community-membership-workflow.md). Validate current target
metadata before preparing the load. If the target cannot accept Continuous,
report the mapping gap; do not silently change the request to Once.

Verify saved criteria and active memberships after loading. Later population
changes and actual withdrawal are separate acceptance scenarios.
