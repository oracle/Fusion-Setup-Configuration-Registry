# Manage Value Sets - Benefits Routing

Consumer dependency: **Application Value Set Foundation Skill**.
Provider: [`core.fusion-api.apps-common.value-sets`](../../../../core/fusion-api/apps-common/value-sets/SKILL.md).
Owning core-skill team: **Common Applications / ApplCore**.

This authored routing reference delegates Benefits `manage-value-sets` work to
the existing provider. Do not create a duplicate product-specific core skill.

## Scoped References and Source Metadata

| Scoped reference | Provider | Exact `ValueSetCode` | Validation status |
| --- | --- | --- | --- |
| Vacation Selling User Value Sets | `core.fusion-api.apps-common.value-sets` | Not supplied | Validation gap: consuming product's exact value set code required |
| Manage Value Sets | `core.fusion-api.apps-common.value-sets` | Not supplied | Validation gap: consuming product's exact value set code required |

Benefits FSM source references (metadata): **Manage Value Sets**.
Retain this source label in the handoff and resulting evidence; it does not
establish a value set code, resource identifier, or execution permission.

## Routing Contract

1. Intake the consuming product, target environment, requested operation, and
   exact `ValueSetCode` required by that product, with its source evidence.
   Pass each exact `ValueSetCode` unchanged to the foundation skill. The scoped
   labels above identify context only. If an exact identifier is not present in
   the scoped references, record an input validation gap; do not invent one,
   normalize a label into a code, or substitute an FSM task code. Request
   authoritative product evidence before the dependent value-set check proceeds.
2. Once the exact code is supplied, use the provider's read-only workflow to
   resolve the definition and relevant current values. Validate the environment,
   privileges, exact code match, and returned resource identifiers through core.
   Do not derive resource IDs from the code or label. Missing, ambiguous, or
   failed resolution blocks dependent proposals and writes; return the provider
   failure class, validation gap, and recommended next action.
3. Respect provider scope: root value-set definitions are read-only under the
   existing provider contract; supported child-value operations follow core's
   workflow. Do not treat a missing definition as permission to create one.
   Before any supported mutation, query current state, present the exact target
   environment, operation, and payload, and obtain explicit approval immediately
   before execution. Do not retry a mutation automatically.
4. Return provider evidence, before/after state when applicable, unresolved gaps,
   and sanitized diagnostics. Persist implementation-run diagnostics and token
   usage in the selected project workspace under the active workflow; exclude
   credentials and sensitive values.

This reference performs no external operations itself. Do not bypass the active
workflow with direct REST, browser, loader, or FSM execution. Provider REST
delegation does not authorize substituting for a Data Loader import workflow.
