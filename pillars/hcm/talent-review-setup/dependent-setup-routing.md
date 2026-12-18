# Talent Review Dependency Routing

Use this guide when a Talent Review taxonomy entry refers to a shared dependency. Retain the local task identity for discovery and traceability; the referenced provider owns its implementation contract.

## Handoff

1. Select a dependency only when the request names it or a consuming Talent Review rule requires it. Taxonomy membership does not make every task mandatory.
2. Read the owning `SKILL.md` and its relevant references. Pass unchanged business requirements, operation, target and project context, artifacts and consumer evidence. Preserve the provider's task identity and execution context; the Talent Review alias is provenance only.
3. For an existing dependency, invoke its declared read/lookup workflow and return resolved identity and readiness evidence to the consumer.
4. For maintenance, invoke a separate provider route with its supported workflow, approvals, immutable artifacts, execution and verification. Template approval does not authorize dependency maintenance. Core Data Loader's own approval remains authoritative when selected by the provider.
5. If the provider is absent, disabled, ambiguous or excludes the operation, return `PROVIDER_SKILL_UNAVAILABLE` with task, operation, scope limitation and next owner action. Preserve the gap under the active project when one exists. Do not substitute direct REST, a browser, a loader or another product alias.

## Owning providers

| Talent Review alias | Provider | Scope |
|---|---|---|
| [Manage Profile Options](talent-review-common/manage-profile-options/SKILL.md) | [core.fusion-api.apps-common.profile-options](../../../core/fusion-api/apps-common/profile-options/SKILL.md) | Follow the provider's supported operations |
| [Manage Administrator Profile Values](talent-review-common/manage-administrator-profile-values/SKILL.md) | [core.fusion-api.apps-common.profile-options](../../../core/fusion-api/apps-common/profile-options/SKILL.md) | Follow the provider's supported operations |
| [Manage Common Lookups](talent-review-common/manage-common-lookups/SKILL.md) | [core.fusion-api.apps-common.lookups](../../../core/fusion-api/apps-common/lookups/SKILL.md) | Follow the provider's supported operations |
| [Manage Standard Lookups](talent-review-common/manage-standard-lookups/SKILL.md) | [core.fusion-api.apps-common.lookups](../../../core/fusion-api/apps-common/lookups/SKILL.md) | Follow the provider's supported operations |
| [Manage Value Sets](talent-review-common/manage-value-sets/SKILL.md) | [core.fusion-api.apps-common.value-sets](../../../core/fusion-api/apps-common/value-sets/SKILL.md) | Follow the provider's supported operations |
| [Manage Descriptive Flexfields](talent-review-common/manage-descriptive-flexfields/SKILL.md) | [core.fusion-api.apps-common.descriptive-flexfields](../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md) | Follow the provider's supported operations |
| [Manage Reference Data Sets](talent-review-common/manage-reference-data-sets/SKILL.md) | No canonical provider available | Provider missing; report gap |
| [Talent Notifications](talent-review-hcm-tool/talent-notifications/SKILL.md) | Talent Review-owned HRR FSM workflow in the local skill | Inspect delivered HRR notifications; approved enabled-state updates and independent readback; no Profile provider delegation |

## Talent Review consumers

[Dashboard Options](talent-review-talent-review-template/configure-talent-review-dashboard-options/SKILL.md) retains its rating-model, metric, analytic-view and box validation. [Potential Assessment](talent-review-potential-assessment/potential-assessment/SKILL.md) retains its TR subscriber, template and owner defaults before invoking Questionnaires. The generic dependency aliases do not replace these consumer workflows.
