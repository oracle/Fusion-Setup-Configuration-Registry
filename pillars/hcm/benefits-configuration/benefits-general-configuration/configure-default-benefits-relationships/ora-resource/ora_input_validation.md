# Default Benefits Relationship Input and Revalidation Contract

This graph follows the enclosing skill's established validation, reference
resolution, required defaults, and selected export workflow. It does not
authorize new external operations or duplicate their lookup mechanics.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Required inputs and edit identity | Require country, usage, and from_date on create; default omitted, null, empty, or whitespace-only to_date to 4712-12-31. Preserve any supplied nonblank to_date and validate it; never replace an invalid or ambiguous date with the default. For edit resolve the exact current row and retain its to_date when omitted, evaluating unchanged values without expanding update fields. Preserve the enclosing skill's allowed-field restrictions and system-controlled columns | Before recommendation review | |
| Data-export matching | Require the enclosing skill's verified complete current-data export from the target environment. Match exact LegislationCode and ProductCd: zero rows selects create, one selects update, multiple blocks identity resolution. Dates are not matching keys. On update retain exported DateTo when to_date is omitted, null, empty, or whitespace-only; verify native FSM update identity and preserve unrelated fields under the enclosing package contract. Failed or incomplete export never selects create | Before defaulting, recommendation review, and loader preparation; repeat matching if Country or Usage changes | |
| Dates | After matching, apply the create To Date default or retain the matched update DateTo before date validation; show the source of the resulting value in validation results and loader preview. Normalize user-provided dates using Date Normalization before validating real calendar dates in YYYY-MM-DD format. Validate retained dates too. Do not reject an unambiguous slash-separated date merely for its separators. Equal or reversed dates go to advisory design review, not a hard date-format failure | Supplied, defaulted, or retained date fields, including Apply changes | |
| Resolved references and defaults | Require the enclosing skill's exact country and usage resolution and supported ProductCd mapping; retain its required FSM defaults | Before recommendation review and whenever relevant values change | |
| Apply revalidation | Compare staged changes with the recorded exact selected proposal. Revalidate all changed values, rerun the established reference resolution if country or usage changes, and recompute affected mappings/defaults. Keep and Skip change nothing. Recompute affected duplicate pairs only among current user-input rows; application data and export completeness are not uniqueness evidence. Rebuild changed CSV artifacts before loader handoff | After a decision and before final warning review | |

## Date Normalization

| Situation | What Happens |
|---|---|
| Year-first input | Trim surrounding whitespace. Accept a four-digit year followed by one- or two-digit month and day using consistent hyphens or slashes, such as YYYY-MM-DD, YYYY/MM/DD, YYYY-M-D, or YYYY/M/D. Parse the components as year, month, and day, validate the real calendar date, then emit YYYY-MM-DD with zero-padded month and day. Preserve the year without two-digit-year expansion. |
| Supplied examples | Convert 1951/01/01 to 1951-01-01 and 4712/12/31 to 4712-12-31 automatically. These are representations of the same calendar dates, not recommended business-date changes. No separate user decision is required for normalization. |
| Already normalized | Validate YYYY-MM-DD and retain it unchanged; repeated normalization is idempotent. |
| Ambiguous or unsupported representation | Ask for an unambiguous year-first date before continuing; never guess day/month order or use the machine locale. Do not truncate a timestamp, apply a timezone, or discard a supplied time component. |
| Invalid calendar date | Return an input-validation error for impossible dates, including invalid leap days or out-of-range components. Do not repair the calendar date, roll it forward, swap fields, or replace it with a default. |
| Review and mapping | Normalize before input validation, strict date-order comparison, recommendation presentation, CSV mapping, and loader-source capture. Use normalized values in DateFrom and DateTo and in the displayed proposals. Show representation conversions in the validation result; keep only permitted sanitized evidence in durable project records. |
| Recommendation decisions and resume | A separator or padding conversion preserves the business date and needs no Apply decision. Keep and Skip retain that same calendar date in canonical form. An Apply proposal must already display exact canonical dates; revalidate those values without changing the selected proposal. Compare warning evidence using normalized calendar dates so a representation-only change does not trigger a fresh warning or invalidate an otherwise matching acknowledgement. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEFAULT_REL.CHECK_INPUT | decision | 10 | validate_input | valid->DEFAULT_REL.REVIEW_PRACTICES;invalid->DEFAULT_REL.HANDLE_ISSUE | none | stop | Verify the complete target-environment data export and exact country/usage matching to select create or update; block ambiguous matches and unsupported native update identity. Apply the create To Date default of 4712-12-31 when absent; preserve supplied dates and omitted edit values. Normalize unambiguous user dates to YYYY-MM-DD under Date Normalization, then confirm enclosing input, identity, resolved reference, and default checks before recommendation review; best-practice failures alone are not invalid input |
| DEFAULT_REL.REVALIDATE | decision | 30 | validate_input | valid->DEFAULT_REL.FINAL_WARNINGS;invalid->DEFAULT_REL.HANDLE_ISSUE | DEFAULT_REL.REVIEW_PRACTICES | stop | Revalidate exact canonical Apply dates and affected mappings; recheck duplicate pairs only in the current user input; Keep or Skip preserve calendar dates in canonical form; equal/reversed dates and submitted duplicate pairs remain advisory |
