# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Copy request | CopyRequestId and a source organization identified by sourceOrganizationId, sourceOrganizationCode, or sourceOrganizationName | Block validation | Use a unique loader request key and resolve the supplied source identity against the selected environment. If multiple selectors are supplied, confirm they identify the same source and retain one selector in ID, code, name order before capturing the source | Every copy request | |
| Target organizations | At least one organizationCopies child with newOrganizationName, newOrganizationCode, and newOrganizationLocationId | Block validation | Use the registered parent-child linkage for each target. Resolve the location in the selected environment and supply its numeric ID as a string | Every copy request | |
| Copy options | copyParamsList as an array of strings | Block validation | Use an empty array for the base copy, with no optional setup selected. Require an explicitly chosen option for each additional category | Every copy request | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Parent and child linkage | Require one parent per copy request key, at least one child per parent, and exactly one parent for each child. Keep CopyRequestId and any registered linkage fields outside the REST body | Every captured source | |
| Target names and codes | Require nonblank names and codes. Resolve collisions within the source and against existing target-environment records. Reject duplicate targets and requests to update, delete, or overwrite an existing organization | Every target | |
| Target location | Require an exact existing location ID in the selected environment. Preserve the identifier as digits in a string without numeric conversion. Location codes and display names are intake values only | Every target | |
| Copy option codes | Accept ORA_RCS_CO_CP_DS for organization data security, ORA_RCS_CO_CP_PP for plant parameters, ORA_RCS_CO_CP_SUBINV for subinventory structure, and ORA_RCS_CO_CP_LOCATOR for locators. Reject duplicate or unknown options | Every copyParamsList | |
| Registered request shape | Require an array of strings for copyParamsList and an array of objects for organizationCopies. Each target object carries the three case-sensitive target fields. Workbook representations and parent linkage follow the live loader template. Evidence of a scalar string, omitted empty array, flattened targets, or unresolved serialization blocks preview | Every prepared copy request | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COPYORG.VALIDATE_INPUT | decision | 1 | validate_input | valid->COPYORG.ENFORCE_DESIGN;invalid->COPYORG.BLOCKED | none | stop | Evaluate the selected task and Data Loader captured source against the required groups and field rules |
