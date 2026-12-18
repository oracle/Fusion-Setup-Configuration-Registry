# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and intent | Exact target, project and create/update/validate intent | Request missing context | Recover confirmed parent context before external operations | Every request |  |
| Header identity | Name and asset BookTypeCode | Request missing name or book | Do not choose a book or create a name | Every set |  |
| Header description | Nonblank Description | Request description | Required by DistributionSetEO and its mandatory validator | Create; supplied update |  |
| Distribution line | UnitPercentage, full depreciation expense account and full Assets location combination | Request missing line values | Accept the customer-supplied complete account and location combinations, either concatenated or as complete labelled segment tuples; request missing components rather than deriving them | Create or changed line |  |
| Reference date | Explicit validation/as-of date or verified application business date from parent context | Request when reference eligibility requires a date and none is verified | Do not substitute the agent machine date or infer BeginDpis as the validation date | Effective account/location/person checks |  |
| Update scope | Existing Name, unchanged book and explicit changed fields; current full owned line set | Request missing identity or delta | Current-state retrieval and maintenance support belong to the reference resolver | Update |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name | Required; maximum 25; preserve case and Unicode, with target serialized limits. No truncation | Every header |  |
| BookTypeCode | Required; maximum 30. Resolve labels rather than assuming a display description is the code | Every header | resolve_ds_book |
| Description | Required; maximum 50. The VM entity is stricter than nullable database documentation; do not inherit CGU optionality | Create or explicit description change |  |
| BeginDpis and EndDpis | Optional real dates. When both are populated require BeginDpis less than or equal to EndDpis, as in both EO compare validators. Dates describe asset date-placed-in-service applicability | Supplied range |  |
| UnitPercentage | Required finite decimal, inclusive range 0 through 100 under the line EO RangeValidationBean. Reject NaN, infinity and nonnumeric values; do not use binary floating point | Every proposed line |  |
| Percentage precision | Require exact representation at up to three fractional places for the reviewed source path; extra trailing zeros may be removed losslessly. Nonzero excess precision needs an explicit corrected allocation; never round silently | Proposed percentages |  |
| Serialized account width | Respect the current contract and reviewed DeprnCcidSegments service precision 255, including line feeds; reject an overlong representation without truncation | Mapped account wire value |  |
| Optional employee | Accept a nonblank PersonNumber or employee listed name supplied as EmployeeName/ListName; either selector is sufficient for lookup. Preserve person-number text, leading zeroes, name spelling and punctuation. Accept WorkEmail as an optional disambiguator; reject conflicting aliases for the same input field. Name and email resolution belongs to resolve_ds_person | Explicit employee assignment | resolve_ds_person |
| Internal fields | Reject caller-supplied DistSetId, DistDefaultId, LocationId, DeprnExpenseCcid, EmployeeId, audit, version, agent and MarkForDelete values. Resolve contract-required identities internally | Supplied technical values |  |
| Unsupported extras | No Distribution Sets DFF, alias or translation input is established by the reviewed model. Reject unknown fields rather than dropping them | Additional input |  |
| Batch identity | Retain row IDs; reject duplicate header Names even across different books, orphan lines and duplicate line reference keys within a set | Single or bulk input |  |

## Source Precision Boundary

DistributionSetDefaultEOImpl.doDML starts its total at BigDecimal 0.000 and
uses equals against 100.000. That comparison is scale-sensitive. The precision
check above is an FSCR compatibility safeguard for this reviewed implementation,
not a claim that the database NUMBER column has a three-digit scale. Final total
allocation is owned only by ora_design_enforcement.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DS.VALIDATE_INPUT | decision | 10 | validate_input | valid->DS.RESOLVE_CONTEXT;missing->DS.REQUEST_INPUT;invalid->DS.HANDLE_ISSUES | none | stop | Apply Required Groups and Field Validation. |
| DS.REQUEST_INPUT | step | 12 | evaluate_result | requested->DS.INPUT_PENDING | DS.VALIDATE_INPUT | stop | Request missing initial business inputs. |
| DS.REQUEST_CONTEXT | step | 25 | evaluate_result | requested->DS.INPUT_PENDING | DS.RESOLVE_CONTEXT | stop | Request missing book/ledger selection identified by the context resolvers. |
| DS.REQUEST_LINE_INPUT | step | 45 | evaluate_result | requested->DS.INPUT_PENDING | DS.RESOLVE_LINES | stop | Request missing mapped line or validation-date inputs identified by line resolvers. |
