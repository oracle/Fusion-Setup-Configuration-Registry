# Receivables Transaction Approval Rules template contract

The [maintained workbook](seeded-templates/TransactionApprovalRulesTemplate.xlsm) is the template for this contract.

| Identity | Value |
| --- | --- |
| Workflow | `FinArTransactionApproval` |
| Workflow type | `Approval` |
| Template version | `11.13.24.10.0` |
| SHA-256 | `841797f6dac93eab3acc7fd5b7ce2dbb3bd0da14122e8675fb470b43edc55e53` |

Read sheet-specific actions, conditions, feature flags and stages from this selected workbook. [Product semantics](policy-interpretation.md) describe their meanings. Use the common validators and declared adapter coverage; preserve unsupported policy requirements and report any gap. A template version is not a Fusion application release. No native macro, live upload or transaction test was executed during metadata onboarding.

## Stages and action exposure

| Sheet | Stage key |
| --- | --- |
| User-Based Approval Rules | `ARTransactionUserBasedApprovalStage` |
| Role-Based Approval Rules | `ARTransactionRolesBasedApprovalStage` |

| Sheet | Action | JSON alias | Value type | Values | Enabled for routing | Column |
| --- | --- | --- | --- | --- | --- | --- |
| User-Based Approval Rules | Approval Routing | `routing` | List | User,Auto Approve | Always | 3 |
| User-Based Approval Rules | User | `assignee` | Free Text | Consumer-supplied value | User | 4 |
| Role-Based Approval Rules | Approval Routing | `routing` | List | Auto Approve | Always | 3 |

## Native representation and local coverage

The template disables datasets and lists and exposes no rule-priority action. Omit `blockParticipant`, `blockName` and `rulePriority`; preserve the stage and rule wrappers. Preserve an empty stage instead of adding an automatic approval rule.

The configured limit is 50 enabled rules per sheet. Static inspection of the
template's enable/edit handlers confirms that disabled rules do not count toward
that sheet's active-rule limit. Both local validation scopes enforce this bound.

Synthetic policy and saved-cell regression cases cover these shapes in the common SRC test suite (`test_product_actions.py`). Native preparation is bounded to scalar conditions and these action fields. Broader expressions use separate authoring review and require native coverage before execution. Native Excel import/save/export and Fusion upload were not executed during onboarding. Use the common skill’s existing review and deployment gates.
