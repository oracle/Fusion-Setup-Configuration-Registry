# Payables lookup REST inputs

Scope: AP_MANAGE_PAYABLES_LOOKUPS, Financials / Payables.
The selected operation's [Payables REST contract](../references/generic-lookup-writes.md) owns request field definitions.
For view-200 code creation, use the separate [FSM package contract](../references/fsm-code-create.md);
REST body fields and this REST preview checker do not define CSV columns.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Supported operation | Read, type/code create or type update | Reject code update with CODE_UPDATE_UNSUPPORTED | Stop at intake before authentication, live reads, preview or approval; no Core or FSM fallback | Any request, every view and category | |
| Request identity | Environment, operation and exact LookupType; optional integer ViewApplicationId for existing types; LookupCode for code operations | Return missing input only for environment, operation or required business keys | Discover an omitted view from the existing exact type; honor an explicitly selected view | Read, code create or existing type update | resolve_payables_lookup_identity |
| Type create identity and body | Environment, exact LookupType, explicit integer ViewApplicationId, resolved ModuleId, Meaning and selected optional fields | Resolve omitted ModuleId from taxonomy; ask for other missing request fields; no discovery of a not-yet-created type | Match body identity to targetKey; use the type-create contract, including an explicitly selected 200 | Generic type create | resolve_payables_lookup_module |
| Code create body | LookupCode, resolved ViewApplicationId, Meaning and selected supported optional fields | Resolve identity before requiring its view in the normalized body; return other missing or invalid fields | Match body identity to resolved targetKey; never replace a conflicting supplied view | Code create | resolve_payables_lookup_identity |
| Type update body | Nonempty object of selected writable type fields | Return invalid request | Use the type-field allowlist and explicit null intent | Type update | |
| Current resource | Exact current type identity and selected before-values | Return unresolved current type evidence | Validate identity and preserve unrelated type fields | Type update | resolve_payables_lookup_resource |
| Existing FSM parent context | Current exact parent identity, Payables ownership and required configuration from the selected environment, supplied by the current task export or conditional REST resolution | Resolve missing context through the reference rules | Accept sufficient exported parent context without an additional parent REST lookup; CSV structure and field semantics remain subject to the FSM contract | View-200 code create | resolve_payables_lookup_parent_context |
| Code audit evidence | Current code-level CreatedBy string; nonblank, at most 64 characters, no control characters; preserve exact value | Return unresolved evidence for the explicit creator inquiry | Use the code audit resolver, not parent or translation values | Explicit creator inquiry | resolve_payables_lookup_code_creator |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| JSON shape | Require an object; reject duplicate keys and non-JSON numeric constants | Preview and body | |
| Code fields | Allow Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence and Tag; LookupCode and ViewApplicationId are create identity | Code create body | |
| Type fields | Allow Meaning, Description and ModuleId | Existing type body | |
| Type create fields | Allow LookupType, ViewApplicationId, ModuleId, Meaning, Description and CustomizationLevel; validate lengths 30, precision 18, 32, 80 and 240 respectively, with Description nullable | Generic type create | |
| String and number contracts | Validate required strings, documented lengths, integer DisplaySequence and ISO calendar dates against the REST contract | Supplied fields | |
| Null intent | Accept null only for nullable fields explicitly selected for clearing; validate the resulting start/end date order | Supplied null or date | |
| EnabledFlag | Require the exact string Y or N when supplied | Code body | |
| Identity and system fields | Reject identity edits, read-only application/audit fields, security overrides, unknown fields and unselected child collections; CustomizationLevel is a create-only field selected by type-create policy, never an update | Write body | |
| Generic top-level fields | SetCode, SetId, ChangeSinceLastRefresh and ReferenceGroupName are not fields of the selected Generic write contract | Generic body | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.INPUT | step | 10 | validate_input | valid->APLKP.LOOKUPS;missing_or_invalid->APLKP.ERROR | none | stop | Read, type/code create or existing type update; reject code updates before lookup |
