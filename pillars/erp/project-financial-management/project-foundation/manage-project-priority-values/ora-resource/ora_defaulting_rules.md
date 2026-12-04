# Project Priority normalization and defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Channel | FSM for service-default base creates and non-DFF code updates; REST for explicit REST or supported non-default language; one DFF create REST, multiple original DFF create records FSM then separate DFF phase | Automatic channel on code operations | No; explicit channel and native-package intent remain authoritative | |
| LookupType | PJF_PROJECT_PRIORITY_CODE | Scope omitted | No; reject conflict | |
| LookupCode | Outside-whitespace-trimmed supplied code | Create only | Disclose trim; never generate, uppercase or truncate | |
| EnabledFlag | Y | Create omits flag | Never replace explicit false/N or default an update | |
| EnabledFlag | Boolean true to Y, false to N | Business boolean supplied | Preserve explicit choice in provenance | |
| Create optional emptiness | Normalize explicit null or empty string to null; native empty cell or explicit REST null | Create explicitly supplies Description, Tag, StartDateActive, EndDateActive or DisplaySequence as empty | Preserve original business value and supplied presence; do not infer zero, text, date or another default | |
| DisplaySequence | Retain null as explicit clear intent; no numeric default | Update explicitly supplies null | Never replace clear intent with zero; explicit integer zero remains a supplied value | |
| Parent channel | FSM for auto/fsm or native-package delivery; REST only when explicitly requested; service-default language | update_lookup_type or update_lookup_security | Reject REST/native-package conflicts and non-default language; never change route after an error | |
| Parent REST access choice | Anonymous to ANON; Authenticated to AUTH; Secure to SECURE; match business choice case-insensitively | Explicit update_lookup_security value | No default, numeric ID, whitespace trim or implicit change; retain business choice and resolved code | |

No inferred Meaning, Description, Tag, dates, ranking or sequence exists on
create. Omitted native optionals serialize as empty cells and require saved-state
verification; REST omits them. Supplied native dates use YYYY/MM/DD; business/REST
dates remain YYYY-MM-DD. Parent/audit cells are never manufactured.

On update, omit unrequested fields from business changes. REST omits them from
its sparse proposal; FSM copies their exact cells from the reconciled current
native row. Explicit null Description, Tag, StartDateActive, EndDateActive or
DisplaySequence is a clear request. Apply the field-specific native customer-code
clear contract in ora_reference_lookups.md; parent Description uses its separate
qualified parent contract in that resource. A clear already satisfied by complete current state is a no-op.
For optional-field clear comparison only, existing empty text and null both
mean already empty. Keep the original observed/native values in preservation
evidence; never apply this equivalence to zero, N or a requested nonempty value.
Omitted DFF values remain untouched; no DFF defaults or clears are inferred.

For parent operations preserve every omitted parent field and all code records.
Only explicit parent Description null requests a text clear; parent Meaning and
REST access cannot be blank/null. Resolve the access choice using the documented
enum authority in ora_reference_lookups.md, not an export or existing setting.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFPR.DEFAULTS | step | 30 | apply_default | applied->PJFPR.PARENT;issues->PJFPR.ISSUES | PJFPR.CONTEXT | stop | Apply only task-owned channel/default/clear normalization to validated request |
