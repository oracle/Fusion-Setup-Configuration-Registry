# Manage Tax Regions — Input Validation

This file owns input shape and comparison contracts. Business-policy gates are
in ora_design_enforcement.md. Intake field names are planning concepts; the
separately identified FSM columns below come from an exported template and are
not a writable REST payload. The contract covers record maintenance. Reporting calculations and filing
eligibility are outside this task's readiness gate.

State (RegionShortName) and Method are required skill inputs
for creation and update candidates. Ask for any missing or blank required value;
never choose a Method on the user's behalf. Description, Code, Amount, From Date
and To Date are optional. Omitted or blank Code does not fail required-field
validation. ReportingLimitMethodCode must be nonblank. Environment and execution context are separate
workflow inputs, not additional mandatory fields on a tax-region entry.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request context | Objective; environment; exact task; requested regions | Return missing inputs | Bind the request to the active task context consumed by core.data-loader.task-hook and the environment captured by Data Loader preflight; check the exact task identity against AP_MANAGE_TAX_REGIONS | Every assessment or change | |
| Proposed field intent | State and Method are mandatory; description, code, amount, from date and to date are optional, with set/clear intent only for requested changes | Missing or blank State or Method fails field-presence validation; ask the user for each missing value; omitted optional fields do not imply clear/default | Collect explicit field intent; compare it with the final immutable package through Task Hook and the supported FSM contract before approval | Proposed changes | |
| Baseline | Environment; capture time; scope; artifact reference; region rows; completeness | Do not classify an absent row from incomplete evidence | Resolve a complete baseline under the selected workflow | Comparing or verifying rows | find_income_tax_regions |
| Import contract | AP_INCOME_TAX_REGION, original 27-column template; State and Method required, Code optional; exact-State create/update/replay, SUM-to-INDIVIDUAL and INDIVIDUAL-to-SUM switches, optional-field clearing, null/zero Amount for both Compare methods and paired date creation/update/clearing; the original complete schema is required; cross-scope migration and omitted-column packages are outside the supported contract | Reject packages outside this supported contract | Preserve the exported schema and validate the requested operation through the Data Loader route | Export/import or maintenance | |

## Field Mapping

The FSM column names and types below define the template mapping. Skill input
requiredness is specified above. Supply ReportingLimitMethodCode explicitly;
do not assume that an import supplies a UI default.

| UI / Audit Label | Table Column | REST Attribute | Read Response Shape | Exported FSM Column | FSM Metadata Type | Write / Import Contract |
|---|---|---|---|---|---|---|
| State | REGION_SHORT_NAME | state | String, maximum 10, non-null; abbreviated region key | RegionShortName | string | Required; unique State key, set only when creating a row; reserved-prefix rule below; match updates by exact State; alternative key strategies are unsupported |
| Description | REGION_LONG_NAME | regionName | String, maximum 240, nullable | RegionLongName | string | Optional; explicit blank update cells clear it to null |
| Code | REGION_CODE | regionCode | Integer/int64, nullable; combined-filing program code | RegionCode | long | Optional; null Code is accepted. When supplied, require a unique integer from 1 through 99 |
| Amount | REPORTING_LIMIT | reportingLimit | Number, nullable | ReportingLimit | decimal | Optional; supplied value must be a decimal greater than or equal to zero; UI labels it USD; preserve supplied precision; do not infer a numeric upper bound or scale |
| From Date | ACTIVE_DATE | startDate | Date, nullable | ActiveDate | date | Optional; serialize as YYYY/MM/DD; explicit blank cells clear populated dates to null. Reporting boundary semantics are outside scope |
| To Date | INACTIVE_DATE | endDate | Date, nullable | InactiveDate | date | Optional; serialize as YYYY/MM/DD; explicit blank cells clear populated dates to null. Reporting boundary semantics are outside scope |
| Method | REPORTING_LIMIT_METHOD_CODE | reportingLimitMethod | String, maximum 25, non-null | ReportingLimitMethodCode | string | Required; ask the user if omitted or blank; no default. use the literal label/code mappings below; SUM-to-INDIVIDUAL and INDIVIDUAL-to-SUM updates are supported; reporting applicability is outside scope |

## Accepted Method Values

Method is required. Ask the user to choose a value if omitted or blank; it accepts only
the following labels and import codes.

| Method Label | FSM ReportingLimitMethodCode |
|---|---|
| Same as federal | FEDERAL |
| Compare sum | SUM |
| Compare individually | INDIVIDUAL |

Reject other supplied labels. Do not silently substitute a label, derive a code,
or insert a default when Method is omitted. Missing Method blocks the candidate
until the user supplies it. Apply the literal mapping above before serializing
a supplied Method into an import candidate; no reporting-context lookup is needed.

## Scope Boundary

Method and Amount are stored configuration values. The skill validates their
representation and persistence, without calculating report thresholds or
checking filing eligibility. No tax year, reporting owner, combined-filing
decision, ledger, BU, supplier or invoice-distribution context is required to
maintain a region record.

## Exported FSM Template Structure

The package contains AP_INCOME_TAX_REGION.csv and ASM_SETUP_CSV_METADATA.xml.
The empty CSV template has a quoted, comma-delimited header with LF line endings
and no data rows. Preserve UTF-8 encoding without a BOM. The metadata names
business object AP_INCOME_TAX_REGION and XML node path
/TenNinetyNineTaxRegionVO/TenNinetyNineTaxRegionVORow. Do not infer support for
additional encodings or non-ASCII input.

| CSV Position | Column | XML Metadata Type |
|---|---|---|
| 1 | RegionShortName | string |
| 2 | RegionCode | long |
| 3 | RegionLongName | string |
| 4 | ReportingLimit | decimal |
| 5 | NumOfPayees | int |
| 6 | ControlTotal1 | decimal |
| 7 | ControlTotal2 | decimal |
| 8 | ControlTotal3 | decimal |
| 9 | ControlTotal4 | decimal |
| 10 | ControlTotal5 | decimal |
| 11 | ControlTotal6 | decimal |
| 12 | ControlTotal7 | decimal |
| 13 | ControlTotal8 | decimal |
| 14 | ControlTotal9 | decimal |
| 15 | ControlTotal10 | decimal |
| 16 | ActiveDate | date |
| 17 | InactiveDate | date |
| 18 | LastUpdateDate | dateTime |
| 19 | LastUpdatedBy | string |
| 20 | LastUpdateLogin | string |
| 21 | CreationDate | dateTime |
| 22 | CreatedBy | string |
| 23 | ReportingLimitMethodCode | string |
| 24 | ControlTotal13 | decimal |
| 25 | ControlTotal14 | decimal |
| 26 | ControlTotal15a | decimal |
| 27 | ControlTotal15b | decimal |

The XML attribute order puts RegionLongName before RegionCode, whereas the CSV
puts RegionCode first. Pair XML names with XML types, then map types to CSV
columns by name; never zip CSV order directly against XML type order. The
template does not establish whether audit/control-total columns are writable,
ignored, or system-maintained. Do not require users to supply these as additional
mandatory entry fields. Do not populate, remove, or derive package columns
without a supported import contract; optional input does not establish CSV
omission or blank-cell semantics.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| State identity | Require State, maximum length 10; RegionShortName is the unique State key and can be set only when creating a row. Reject duplicate input states pending reconciliation and a create using an existing State. Reject a case-insensitive ORA_ prefix for user-created rows; the exemption for application-supplied rows must not be impersonated. Do not impose a two-character/US-state-list rule or silently normalize keys. Apply these validation rules in Task Hook; use the named baseline resolver for create absence and update matching | Creating or matching requested rows; changing State on an existing row is unsupported | find_income_tax_regions |
| Code value | Optional; omitted or blank Code does not fail required-field validation. When supplied, require an integer from 1 through 99 inclusive. RegionCode is a unique alternate key. Reject duplicate supplied codes and conflicts with another existing State; retaining the current row's own Code is not a duplicate. Apply the validation checks in Task Hook against a complete baseline | Supplied Code on creation or change | find_income_tax_regions |
| Description length | When supplied, require at most 240 characters; preserve explicit clear versus omitted update intent | Supplied Description | |
| Baseline record shape | Map the complete data export by the named FSM columns in Field Mapping; preserve blank/null versus numeric zero. Optional REST responses use the corresponding REST attributes and remain separate cross-check evidence. Distinguish malformed or incomplete evidence from absent records | Consuming a region baseline or verification export | find_income_tax_regions |
| Amount representation | Optional; when supplied require a decimal greater than or equal to zero. Use decimal comparison and preserve zero versus null versus omitted. Do not invent a fixed precision, scale, upper bound or two-decimal rule. The UI labels Amount as USD. Reject nonfinite values. Do not round or truncate to make a value fit; if package validation or Fusion rejects the supplied number, report the actual error and stop that row. Do not infer numeric limits beyond the declared contract | Comparing or proposing amounts | |
| Date representation | Dates are optional. Serialize supplied valid calendar dates as YYYY/MM/DD. Explicit blank ActiveDate and InactiveDate cells clear both existing dates to null. Preserve omitted versus explicit-clear intent; reject malformed calendar dates without correction. These rules cover format and persistence, not reporting eligibility | Supplied dates or explicit date clearing within the supported contract | |
| Date order | Require From Date less than or equal to To Date whenever both resulting dates are non-null; equal dates are valid. Compare parsed calendar dates, not input strings. For updates, combine explicit set/clear intent with preserved baseline values before comparing, including when only one date changes. If either resulting date is null, skip this comparison without inventing the missing date. Reject a reversed range before preview or upload; report the conflicting dates and ask for correction without swapping them | Creation or update candidates containing dates; use the complete baseline for omitted update fields | find_income_tax_regions |
| Method value | Require Same as federal, Compare sum, or Compare individually; reject missing, blank or other labels. Ask the user for missing Method; do not default. Use the literal label/code mappings. SUM-to-INDIVIDUAL and INDIVIDUAL-to-SUM changes are supported; do not infer support for transitions involving FEDERAL. No report calculation is required for record maintenance | Every creation or update candidate; code mapping before serialization | |
| Before/after comparison | Match exact State in a complete baseline; compare all seven business fields and exactly one matching row. Compare Code numerically and Amount as a decimal; preserve null separately from zero and blank input. Verify intended changes, unchanged fields, absence of duplicate State and unchanged business values on unrelated rows in the complete baseline. Repeated identical planning input must not propose duplicate creates; a requested replay is an explicit operation, not automatic retry authority | Every plan and post-import verification | find_income_tax_regions |
| Omitted field versus explicit clear | Keep distinct field intent in the plan. Do not serialize omitted update input as blank Code, Description, Amount, From Date or To Date cells: blank cells clear those values to null. Only explicit reviewed clear intent permits those blanks on an existing row. Do not blank omitted date input. Omitted CSV columns and alternative clear encodings are unsupported; preserve all 27 template columns | Preparing a candidate | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Baseline is incomplete or ambiguous | Blocked | Complete or reconcile the baseline before declaring rows missing or unchanged | find_income_tax_regions |
| Method is absent or unsupported | Blocked | Ask for a supported Method; apply the literal Accepted Method Values mapping | |
| Request needs cross-scope migration, State renaming, omitted CSV columns, alternative clear markers, deletion or rollback | Blocked for that request | Explain the unsupported operation; ordinary create and same-State maintenance use the declared contract | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR.INPUT | step | 10 | validate_input | valid->TR.LOOKUPS;missing->TR.ERROR;invalid->TR.ERROR | none | stop | Validate normalized task inputs and available baseline artifacts before progressing |

## Acceptance Scenarios

Use these scenarios to review candidate validation.

| Case | Expected Result |
|---|---|
| New synthetic state XTEST with only State supplied | Fail field-presence validation for missing Method; ask for Method |
| State and supported Method supplied; Code and other optional business fields omitted | Pass field-presence validation; import readiness remains a separate check |
| State missing even when optional fields are present | Fail business-field presence validation |
| Method omitted or blank | Block and ask the user to select Method; do not insert FEDERAL or any other default |
| Method is Same as federal | Accept the explicit business label and use the FEDERAL mapping within the supported contract; do not infer a reporting formula |
| Method is Compare sum | Map to SUM using the Accepted Method Values table; do not infer report output |
| Method is Compare individually | Map to INDIVIDUAL using the Accepted Method Values table; do not infer report output |
| Method is an unsupported label such as Other | Reject the supplied label; do not substitute a supported value |
| Identical desired fields and complete baseline | Unchanged; no proposed mutation |
| Repeated identical plan | Same row classifications; no duplicate creates |
| Two input rows share a state | Conflict; require reconciliation |
| State has 10 characters versus 11 characters | Length check accepts 10 and rejects 11; all other checks still apply |
| User-created State is ORA_TEST, ora_test or OrA_TEST | Reject the reserved prefix case-insensitively |
| Existing row is renamed by changing State | Reject as an unsupported State key update; do not silently convert to create/delete |
| State is changed on any saved row | Reject; State remains insert-only after creation regardless of audit metadata |
| LAST_UPDATED_BY is SEED_DATA_FROM_APPLICATION or another audit value | Apply the same non-key business-field checks as for every other row; no origin-specific restriction or waiver. State stays unchanged; package, approval and verification gates still apply |
| Code omitted or blank | No missing-required-field error and no inferred Code; preserve omitted versus explicit-clear intent for updates |
| Code is 1 or 99 | Pass integer/range checks; still require uniqueness |
| Code is 0, 100, negative, fractional or nonnumeric | Fail Code type/range validation |
| Two distinct States use the same non-null Code | Conflict under the unique alternate-key rule |
| State missing or ambiguous | Block row matching |
| Fresh complete populated task data export includes all 27 headers and all seven business fields | Eligible baseline after environment, object, scope, freshness and duplicate checks; REST access is not required |
| Header-only template is supplied as a baseline | Reject as baseline evidence; obtain a populated --data export |
| Optional REST cross-check returns 403 while the export passes all baseline checks | Record optional REST unavailable; retain the valid export baseline |
| Pre-import export is reused for persisted verification | Reject stale verification evidence; obtain a new post-import data export |
| An explicitly selected optional REST collection page returns hasMore=true | That REST cross-check remains incomplete; it does not invalidate a separately complete export |
| Amount 0, null, and omitted occur | Preserve three distinct meanings |
| Amount is negative or nonnumeric | Reject the supplied value |
| Amount is 0 or a positive decimal such as 12.345 | Pass the nonnegative-value check; preserve precision without invented two-decimal rounding; final package validation still applies |
| Date with an invalid calendar day | Invalid input; no silent correction |
| Description omitted for existing synthetic state XTEST | Preserve field intent as unchanged; do not clear description |
| Code, Description or Amount omitted from an update request | Preserve unchanged intent; do not convert omission into a blank CSV cell |
| Reviewed blank Code, Description and Amount cells submitted for an existing synthetic row | Clear all three fields to null; verify each field independently after import |
| Explicit paired date clear after a verified nonblank-date baseline | Blank cells clear both dates to null; require explicit clear intent and independent read-back |
| Valid nonblank date pair supplied | Use YYYY/MM/DD serialization and verify persisted values after creation or update; do not infer reporting eligibility |
| From Date is before To Date | Pass date-order validation; other checks still apply |
| From Date equals To Date | Pass date-order validation; do not require a strictly earlier From Date |
| From Date is after To Date | Reject before preview or upload; do not swap or adjust dates |
| Update changes only From Date to later than the preserved To Date | Reject using the resulting date pair from the requested change and baseline |
| Update changes only To Date to earlier than the preserved From Date | Reject using the resulting date pair from the requested change and baseline |
| Update changes one date to equal the preserved other date | Pass date-order validation; preserve the omitted date |
| Either resulting date is null, including an explicit clear | Skip only the date-order comparison; preserve the other date and apply all remaining validation |
| Explicit clear requested outside the supported null contract | Block candidate preparation |

## Contract Boundaries

Apply the declared field checks and reject unsupported operations when requested.

| Area | Boundary | Owning Resource |
|---|---|---|
| Interface evidence | Use the declared FSM field and operation contract for every row. UI editability alone does not replace field validation, package validation, exact-load approval or independent persisted-value verification | ora_design_enforcement.md |
| Audit metadata | SEED_DATA_FROM_APPLICATION and other CreatedBy/LastUpdatedBy values do not determine maintenance eligibility or add a validation/waiver requirement. Keep them as evidence only and preserve State on every saved row | ora_input_validation.md |
| Method changes | Do not infer support for FEDERAL-to-Compare or Compare-to-FEDERAL updates, or Method switches with null/zero Amount | ora_input_validation.md |
| Date combinations | Apply date-order validation to the resulting pair, including partial updates; this validation does not establish additional import combinations or reporting behavior | ora_input_validation.md |
| Input limits | Apply the declared State, Code, Description, Amount and Method checks; do not invent additional precision or numeric limits | ora_input_validation.md |
| Package variations | Do not infer support for non-ASCII input or multirow mixed outcomes; omitted columns, alternative clear markers and populated audit/control-total fields are outside the supported package contract | ora_input_validation.md |
| Recovery | Follow the prescribed timeout, partial-success and concurrent-change handling; automatic rollback and deletion are unsupported | ora_error_handling.md |

Reporting outputs, filing eligibility and audit-policy assurance are separate
workflows and do not require a readiness waiver for ordinary record maintenance.
