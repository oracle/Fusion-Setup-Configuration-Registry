# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and intent | Exact environment, selected project and create/update/validate intent | Request missing target or intent | Reuse confirmed parent context before external operations | Every request |  |
| CGU name | Business Name or CashGeneratingUnit | Request the CGU name | Do not generate a name on the user's behalf | Every row |  |
| Book scope | BookTypeCode or business book selection; explicit unassigned/no-book selection | Ask which book or whether the unit is intentionally unassigned | The VM model permits null BookTypeCode; this workflow requires an explicit scope decision, not an Oracle mandatory-book claim | Every identity |  |
| Update delta | Exact existing name/book scope and explicitly changed Description or status | Request the intended non-key change | Do not infer a rename or book move | Update |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| CGU name | Require nonblank CashGeneratingUnit; maximum 30 under CashGenUnitEO. Preserve supplied case and text; never truncate | Supplied name |  |
| Book code | Maximum 30 under CashGenUnitEO; resolve labels through the owning book workflow rather than assuming a display name is a code | Selected-book scope | resolve_cgu_book |
| Description | Optional; maximum 240 under CashGenUnitEO. Do not require it merely because Oracle's creation example includes it | Supplied Description |  |
| Status input | Accept business Enabled or Disabled Yes/No, or explicit DisabledFlag=Y/N under the verified string contract. Reject contradictory alternatives. Status conversion belongs to Status Mapping in ora_reference_lookups.md | Supplied status |  |
| Technical inputs | Reject caller-supplied CashGeneratingUnitId, audit/version/agent fields and arbitrary storage fields | Explicit technical inputs |  |
| Additional fields | No KFF, DFF, translation, effective-date or hierarchy input is established by the reviewed CGU model. Reject unsupported fields with a precise contract gap rather than dropping them | Additional input |  |
| Batch shape | Validate every row; retain row identifiers; reject duplicate name/book/null-scope keys and conflicting alternate input forms | Single or bulk request |  |

## Supported Input Scope

Create, update Description/status, and validate/compare are supported planning
operations through the declared FSM route. Rename, book reassignment, delete,
asset allocation and impairment transactions are outside this setup workflow.
Character precision is source evidence; additionally honor the current target
contract's serialized length/byte constraints. No uppercase-name rule or
corporate-only book restriction was found in the reviewed CGU entity or UI LOV.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CGU.VALIDATE_INPUT | decision | 10 | validate_input | valid->CGU.RESOLVE_REFERENCES;missing->CGU.REQUEST_INPUT;invalid->CGU.HANDLE_ISSUES | none | stop | Apply Required Groups, Field Validation and Supported Input Scope. |
| CGU.REQUEST_INPUT | step | 12 | evaluate_result | requested->CGU.INPUT_PENDING | CGU.VALIDATE_INPUT | stop | Return the missing initial business inputs. |
| CGU.REQUEST_REFERENCE_INPUT | step | 25 | evaluate_result | requested->CGU.INPUT_PENDING | CGU.RESOLVE_REFERENCES | stop | Return missing business selection identified by the owning reference resolver. |
