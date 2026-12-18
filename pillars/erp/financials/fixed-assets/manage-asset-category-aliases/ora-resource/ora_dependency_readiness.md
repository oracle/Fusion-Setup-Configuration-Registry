# Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| category_alias_system_controls | System Controls | Yes | Resolve alias structure context | Verify | Current populated System Controls FSM export | resolve_category_alias_system_controls | Select the current enterprise and its structure reference | Consume System Controls Export Resolution in ora_reference_lookups.md | Verified enterprise/structure reference and evidence source |
| category_alias_structure | CAT# structure and shorthand availability | Yes | Every request | Verify | Resolved System Controls and current KFF evidence | resolve_category_alias_structure | Select the owning CAT# instance | Apply Instance Eligibility | Instance and segment mapping |
| category_alias_existing | Existing alias state | Yes | Create, update or validate | Verify | Complete current same-task data export | resolve_category_alias_existing | Importer may update an existing Name in the same instance | Consume Operation Classification in ora_reference_lookups.md | Alias identity and current requested-field state |
| category_alias_values | Supplied segment values | Conditional | At least one component is supplied | Verify | Owning Value Sets grouped workflow | resolve_category_alias_values | Only supplied components need membership validation | Use the component resolver missing-input result | Per-component eligibility |
| category_alias_package | Immutable artifact | Yes | An import delta is requested | Verify | Current task template/spec and reviewed final artifact | resolve_category_alias_package | Require successful package resolver output | Correct package shape and approved scope before import | Artifact hash and shape result |

## Instance Eligibility

Require the resolved CAT# instance to be enabled. For selectable alias use,
require ShorthandAliasEnabledFlag to be enabled. Consume the structure resolver
result; return missing enablement/deployment work to the owning KFF workflow.
Do not add an independent deployment-status lookup or deploy from this task.

## Translation Readiness

Explicit translation changes require resolve_category_alias_languages before
package preparation. The resolver owns language lookup mechanics; the import
metadata owns translation joins and required columns. A source-language change
without verified language or join evidence blocks only the affected requested
translation operation.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Applicable references and contract evidence are complete | Only declared read-only lookups; create remains parent/loader gated |
| Missing | Business inputs or setup are absent | Return to owner or request input; no automatic prerequisite changes |
| Unverified | Transport/auth, incomplete coverage or ambiguous identity | Stop; never classify failed retrieval as absence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAA.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | ready->CAA.RESOLVE_VALUES;blocked->CAA.HANDLE_ISSUES | CAA.RESOLVE_CONTEXT | stop | Apply Dependency Rules, Instance Eligibility and Translation Readiness to the resolver results. |
| CAA.FINAL_READINESS | decision | 90 | resolve_dependency | ready->CAA.HANDOFF;blocked->CAA.HANDLE_ISSUES | CAA.CHECK_ARTIFACT | stop | Require all applicable dependency results and package resolver output to remain verified for the unchanged request. |
