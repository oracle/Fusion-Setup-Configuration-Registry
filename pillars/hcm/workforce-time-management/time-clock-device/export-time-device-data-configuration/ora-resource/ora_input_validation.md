# Export Time Device Data Configuration Input Validation

## Source Basis

- Developer request, 5 November 2026: REST-based tasks under Workforce Time Management use #NULL when the user explicitly requests to remove or clear fields.
- Existing task manifest declares REST import mode but no Business Object; no writable execution contract or runtime resource set was provided.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Execution contract | TBD: registered Business Object, supported operations, editable nullable fields, identity and provider metadata contract | Block before validation is declared complete, sample generation, approval or execution | Obtain and author the missing task-specific contract; REST import-mode metadata alone does not authorize a field clear or a provider call | Every field-clear request | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Explicit field-clear intent | Interpret an explicit user request to remove or clear a field, or the exact #NULL marker, as clear intent for that field on the selected existing record; retain the exact uppercase #NULL marker in the task input handed to core.data-loader. Do not interpret a request to delete a record, remove a child row, or unselect a checkbox as a field-null request | A supported update or correction explicitly requests field clearing | |
| Omission is not clearing | An omitted field or blank input cell alone does not request clearing. Preserve the task's existing omission and unchanged-value rules; never generate #NULL from silence, zero, false, or an empty optional row | A field has no explicit clear intent | |
| Clear eligibility | Accept clear intent only for an editable, nullable field supported by the selected task operation and current provider metadata. Preserve required and conditional requirements, immutable fields, persisted keys, parent-child correlations and effective-date context. Block unsupported or unknown clearing before provider handoff; do not infer nullability from optional user intake | A field has explicit clear intent | |
| Clear validation precedence | Validate clear intent separately before applying value-only type, enum, date, numeric, Boolean or reference-selection checks. An eligible #NULL marker is not a literal business value or a lookup search term. Reject a required or non-nullable field clear rather than substituting a default or dropping the change | A field has explicit clear intent | |
| Clear input fidelity | Keep the target field present with the exact #NULL marker in prepared task input, including supported parent and child fields. A clear-only update is an explicit change; do not omit it under populated-field-only rules or replace it with a blank cell, the text null, a current value or a default. Provider-owned processing and approval remain authoritative | An eligible clear is prepared for core.data-loader | |
| Clear scope | A field-clear request does not authorize a new operation, collection replacement, child deletion, direct REST mutation, metadata lookup or alternate execution route. Keep all existing identity, capability, dependency, usage-review and provider approval gates | A field has explicit clear intent | |
| Requested-clear summary | Show each accepted explicit clear using its business field label and the business value Cleared in the existing change summary before provider-owned approval. This is an exception to omission of blank or null summary values; never display #NULL as a selected business value or applied default | An update or correction contains an eligible explicit clear | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ETDDC.VALIDATE_CLEAR_INPUT | decision | 10 | validate_input | valid->ETDDC.EXECUTION_BLOCKED;missing->ETDDC.EXECUTION_BLOCKED;invalid->ETDDC.EXECUTION_BLOCKED | none | stop | A field-clear request is supplied; execution remains blocked until the Required Groups contract is authored and reviewed |
