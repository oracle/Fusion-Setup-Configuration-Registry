# Manage Funds Capture Profile Options Input Validation

This file validates the supplied profile request. Definition
capabilities, current-record evidence, business value validity, and approval
are evaluated by their owning later nodes.

## Source Authority

- [Apps Common Profile Options](../../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) owns profile reads and configured-value operations.
- [Core profile-options reference](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md), sections 1 and 2, defines profile identity, levels, scope keys, and explicit value inputs.
- The enclosing generated task manifest and knowledge/setup-task-catalog/effective/setupTasksAll.json define IBY_MANAGE_PROFILES:_FUNDS_CAPTURE under Financials / Customer Payments.

## Required Groups

Classify the requested read as definition, configured value, or effective
session value. All writes and preparation of writes target configured values.
These classifications are task context, not additional REST body fields.
Clarify a read only when its intended result cannot be inferred.

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target environment | fusion_environment_context identifying the requested environment and base URL | Invalid input; stop before lookup | Supply the target environment context through the active implementation workflow | Every direct request | |
| Exact profile identity | ProfileOptionName supplied for the requested Funds Capture task | Invalid input; stop before lookup | Supply the exact profile option code; do not derive a code from the task label | Every direct request | |
| Requested action | Read a definition, configured value or effective session value; delete; an explicit operation restriction; User create-or-update; or prepare/set the supplied value | An omitted create/update choice is valid for a value-setting request; select it after the scoped read. Stop only when the intended action is genuinely ambiguous | Preserve the requested read result or value-setting intent and any explicit operation restriction | Every direct request | |
| Requested level | One explicit level: Site, Product, or User | Invalid input; stop before lookup | State the intended configured-value scope | Configured-value request | |
| Product scope key | Exact application identity accepted by [core Product guidance](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#product-level-values) | Invalid input; stop before lookup | Supply the intended Product scope through core's input contract | Configured-value request at Product level | |
| User scope key | Exact UserName accepted by [core User guidance](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#user-level-read-create-and-update) | Invalid input; stop before lookup | Supply the intended User scope; delegate identity resolution to core | Configured-value request at User level | |
| Intended stored value | Explicit ProfileOptionValue | Invalid input; stop before lookup | Supply the intended value; an omitted field does not request a default or a clear | Request prepares/sets a value, or operation is create, update, or User create-or-update | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Task identity | Require IBY_MANAGE_PROFILES:_FUNDS_CAPTURE and Manage Funds Capture Profile Options in the selected Financials / Customer Payments context; route another task through its own skill | Every direct request | |
| Operation selection | Accept the requested action without requiring a create/update choice before reads. For unrestricted value-setting intent, use confirmed scoped-record existence to select update or create. Preserve explicit restrictions; User create-or-update requires User level and that requested form | Every direct request | |
| Profile identifier shape | Require an explicit internal profile option code; preserve that exact identifier for the core definition read | Every direct request | |
| Level shape | Require Site, Product, or User and the corresponding conditional input group; do not infer a level from an exported row | Configured-value request | |
| Read scope | Definition and effective-session reads require no configured level or scope key. Effective-session reads use the authenticated session; a supplied username cannot select another user's effective session | Definition or effective-session read | |
| Desired-value presence | Require an explicitly supplied ProfileOptionValue; preserve its supplied content for the later design and provider validation, without inventing a value domain or business default | Request prepares/sets a value, or operation is create, update, or User create-or-update | |
| Delete request shape | Require the exact profile and scope identifiers; the existing record and current value are supplied by the owning resolver and dependency check | Operation is delete | |
| Resource identifier use | Apply the core effective-resource and configured-resource identity contracts without substituting identifiers between them | A resource identifier is supplied | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCP.INPUT | step | 1 | validate_input | valid->FCP.LOOKUPS;invalid->FCP.ERROR | none | stop | A direct profile-value request is selected |
