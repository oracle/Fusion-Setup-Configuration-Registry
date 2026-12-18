# External Bank Account Approval template contract

The [maintained workbook](seeded-templates/ExternalBankAccountApprovalRulesTemplate.xlsm) is the template for this contract.

| Identity | Value |
| --- | --- |
| Workflow | `FinPmtExtBankAccountApproval` |
| Workflow type | `Approval` |
| Template version | `11.13.25.04.0` |
| SHA-256 | `c8634d8a734a1e26fb7d872945387b7d03bace760e9fcd3a2de3c16757f510ba` |

Read sheet-specific actions, conditions, feature flags and stages from this selected workbook. [Product semantics](policy-interpretation.md) describe their meanings. Use the common validators and declared adapter coverage; preserve unsupported policy requirements and report any gap. A template version is not a Fusion application release. No native macro, live upload or transaction test was executed during metadata onboarding.

## Stages and action exposure

| Sheet | Stage key |
| --- | --- |
| Approval Rules | `ExternalBankAccountApprovalStage` |

| Sheet | Action | JSON alias | Value type | Values | Enabled for routing | Column |
| --- | --- | --- | --- | --- | --- | --- |
| Approval Rules | Approval Routing | `routing` | List | Users in Parallel,Role,Auto Approve,Auto Reject | Always | 3 |
| Approval Rules | User | `assignee` | List or Free Text | External Bank Account Owner.Account Owner User Name | Users in Parallel | 4 |
| Approval Rules | Role | `assignee` | Free Text | Consumer-supplied value | Role | 5 |

## Native representation and local coverage

The template disables datasets and lists and exposes no rule-priority action. Retain named blocks and their serial participant expression, and omit `rulePriority`. The local native adapter supports the four routing choices above; its coverage does not imply parallel block-graph support. `Users in Parallel` is a recipient-routing action.

The username outcome `External Bank Account Owner.Account Owner User Name` identifies the account owner; it is not an account-holder display name. Add optional facts/attributes through supported template controls. The blank seed initially has no condition attribute selected; native saved-cell checks must verify the intended headers and values after preparation.

Synthetic policy and saved-cell regression cases cover these shapes in the common SRC test suite (`test_product_actions.py`). Native preparation is bounded to scalar conditions and these action fields. Broader expressions use separate authoring review and require native coverage before execution. Native Excel import/save/export and Fusion upload were not executed during onboarding. Use the common skill’s existing review and deployment gates.
