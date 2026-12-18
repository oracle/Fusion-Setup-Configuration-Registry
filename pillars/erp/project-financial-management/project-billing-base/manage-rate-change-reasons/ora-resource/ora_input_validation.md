# Rate Change Reason Input Validation

The fixed setup is PJB_DISCOUNT_REASON, application view 0 and set 0. Desired input is not evidence of existing setup. This draft supplies task rules; it does not submit configuration. CREATE and UPDATE below refer to intended_operation when operation is validate. A ready task plan is required; current data, contract compatibility and approval are checked at the appropriate workflow stage.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RCR.INPUT | step | 10 | validate_input | valid->RCR.DEFAULTS;issues->RCR.ERROR | none | stop | Every preparation request; evaluate Required Groups and Field Validation; collect independent input issues without executing dependent reads for invalid identities |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation and target | operation create, update or validate; intended_operation create or update for validate only; selected environment and exact task code | RCR_INPUT_MISSING: name missing operation or target; hold preparation | Business owner supplies intent; invoking workflow supplies selected environment | Every request |  |
| Request shape | run_id, operation, intended_use_date and nonempty records; intended_operation for validate; optional approved_spaced_codes | RCR_INPUT_MISSING | Use exact JSON request keys; intended_use_date is a valid ISO YYYY-MM-DD, separate from saved dates and consumer availability | Every request |  |
| Reason identity | LookupCode and fixed LookupType PJB_DISCOUNT_REASON; no name-to-code inference | RCR_INPUT_MISSING: LookupCode is required | Supply exact stable code | CREATE and UPDATE |  |
| Create display | Nonempty Meaning; optional Description, Tag, EnabledFlag, StartDateActive, EndDateActive and DisplaySequence | RCR_INPUT_MISSING: Meaning is required | Supply approved display text | CREATE |  |
| Update intent | Exact existing code plus at least one explicit requested field change or clear_fields entry; distinguish omission, replacement and clearing | RCR_INPUT_AMBIGUOUS: changed and preserved fields must be explicit | Supply intentional changed fields; leave unchanged fields omitted in intent, not a guessed native representation | UPDATE |  |
| Spaced-code acknowledgment | Optional approved_spaced_codes: unique exact strings limited to requested codes containing spaces; this is request metadata, never a native CSV field | Omitted means no retained-code acknowledgment is recorded | Validate exact membership and list shape; design enforcement owns the required customer decision | When supplied |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Allowed operations | Accept one create or update intent per batch, or nonmutating validate with intended_operation. Accepted request keys are run_id, operation, intended_operation, intended_use_date, records and approved_spaced_codes. Accepted record keys are LookupCode, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, Tag and clear_fields; fixed LookupType/app/set come from task scope, not record columns. Reject unknown request/record keys, empty batches, duplicate requested codes and duplicate JSON properties before reads. Only customer reason CREATE and explicit UPDATE are proposed. Refuse DELETE, recoding, predefined-row mutation, parent type metadata, native translations, DFFs and lookup extensions with RCR_SCOPE_UNSUPPORTED | Every request |  |
| LookupCode | Nonblank exact string, at most 30 characters; reject control characters. Preserve supplied case and characters without silent trimming or uppercase conversion; require exact stable identity on UPDATE. Design enforcement owns the spaces decision; never rename an existing code | CREATE and UPDATE |  |
| Meaning | Required nonnull, nonempty, non-whitespace text on CREATE and whenever supplied on UPDATE; at most 80 characters. Reject an explicit clear, null, empty or whitespace-only replacement before preparation. Omitted UPDATE Meaning preserves the saved value; duplicate and language checks belong to design enforcement | CREATE or explicit Meaning update |  |
| Description | String at most 240 characters when nonnull. Omitted UPDATE intent preserves it. Accept null only when named in clear_fields; reject empty or whitespace-only text. Literal text null remains text, not a clear marker | Supplied Description |  |
| Tag | Optional string at most 150 characters when nonnull. Preserve exact nonblank content including punctuation, signs and case; no trimming, splitting, array conversion or inferred vocabulary. Omitted UPDATE Tag preserves its saved value; accept null only when named in clear_fields and reject empty/whitespace-only text; a clear directive must use an absent or null value. Clear policy and native mapping belong to design enforcement | Supplied Tag |  |
| EnabledFlag | Only explicit Y or N. Explicit null is invalid. Do not interpret present blank as omitted; create default belongs to Standard Defaults | Supplied EnabledFlag |  |
| Dates | Optional valid calendar dates represented as YYYY-MM-DD when nonnull. Accept null only when named in clear_fields; reject blank text. Preserve exact date-only intent without timezone conversion. Resulting date-order policy is owned by design enforcement | Supplied dates |  |
| DisplaySequence | Optional integer value fitting 18 decimal digits. Reject booleans, numeric strings, fractions, overflow and lossy conversion. For a fraction ask for a positive whole number such as 10 or 20 and wait; never round. Retain omitted versus supplied presence. Accept null only when named in clear_fields; reject blank text. Zero is a value, not a clear. Design enforcement owns the supplied-negative policy; ties do not guarantee display order | Supplied DisplaySequence |  |
| Required-field clear | Reject explicit clear intent, null, empty, quoted-empty or whitespace-only supplied values for LookupCode, fixed LookupType, Meaning or EnabledFlag with RCR_REQUIRED_FIELD_CLEAR. These are not optional native clears. Reject the entire proposed batch before packaging/upload and collect independent issues. Omitted nonkey UPDATE fields preserve saved values; identity remains mandatory. CREATE EnabledFlag defaults to Y only when absent, never when explicitly cleared. Do not silently restore, infer or fabricate a replacement for a required field | CREATE and UPDATE |  |
| Clear directive shape | Per-record clear_fields is an optional list of unique exact field-name strings. A listed field must be absent or null, never accompanied by a replacement value. An empty list has no clear intent; a nonempty list is UPDATE-only. Reject duplicate entries, malformed lists, unknown record keys and ambiguous presence before reads or packaging with RCR_CLEAR_INTENT_INVALID. Design enforcement owns the allowed fields and UPDATE-only policy. clear_fields is request metadata and never a native CSV column | When supplied |  |
| Native value representation | Missing nonkey header, present empty, quoted-empty, whitespace and literal null are distinct. Use only the field-specific qualified representation selected by design enforcement for clear_fields. A raw empty/quoted-empty CSV cell is not customer clear intent; require the per-record intent mapping. Omitted intent must not become a present blank. Do not invent preserve or clear markers | Any proposed native artifact |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Current state, seed ownership or reader coverage is unavailable | RCR_REFERENCE_UNAVAILABLE; dependent uniqueness, preservation and no-op checks are Not assessed | Hold the affected operation for the implementation owner; never treat failed reads as absence | find_rate_change_reason |
| Input is syntactically valid | Input checks alone do not establish existence, eligibility, target route readiness or approval | Continue only through the declared task graph |  |
