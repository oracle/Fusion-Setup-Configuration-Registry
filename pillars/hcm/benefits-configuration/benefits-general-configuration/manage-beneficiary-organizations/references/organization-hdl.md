# Beneficiary Organization HDL

## Scope and business object

`BEN_MANAGE_BENEFICIARY_ORGANIZATION` (Manage Beneficiary Organizations) uses
the `Organization` HDL business object. The generated root file is
`Organization.dat`; retain that exact filename and the live template's metadata
order. This task creates and maintains beneficiary organization master records;
it does not create participant beneficiary links, beneficiary enrollment, or
trust records through `PersonBeneficiaryOrganization`.

Use only the `Organization` root and the operation-required
`OrgUnitClassification` association for a normal beneficiary-organization
request. Exclude `OrgInformation` and every Organization Information EFF
section from the generated DAT file, even when those sections appear in the
live template or source workbook.

## Classification defaults

Always apply `ClassificationName=Beneficiary Organization` to the `Organization` and
`OrgUnitClassification` rows before required-field validation and source
preparation. This task default is fixed: fill an omitted name and replace a
blank or conflicting supplied name with `Beneficiary Organization`, disclosing any replacement.
Do not ask for `ClassificationCode`, derive a code, or perform a classification
reference lookup. Use the name alone; omit `ClassificationCode` from generated
DAT metadata, or leave its column blank when the current template retains it.
Validate the name-based source through `core.data-loader`. If live metadata
does not support that source, report a catalog/metadata gap without requesting
a classification code, inventing a value, or bypassing Core.

## Location derivation

Collect one complete location input pair for each create or update row:

- explicit `LocationCode` and `LocationSetCode`; or
- Task Location Name and Location Set Name.

When both explicit code values are supplied, skip `locationsLov` and map them
unchanged to the `Organization` DAT `LocationCode` and `LocationSetCode`
attributes. Do not replace, normalize, or derive either value.

Otherwise, require both location-name values and use the declared shared REST
client for a read-only `GET /hcmRestApi/resources/latest/locationsLov` request
effective on the beneficiary organization's `EffectiveStartDate`. Set the
endpoint's effective-date parameter to that start date using the live endpoint
contract and send `REST-Framework-Version: 9`. Filter for an exact `LocationName` and exact `SetName` match; do not trim, case-fold, partially match, or select a closest result. Require exactly
one response, then map its `LocationCode` to DAT `LocationCode` and its
`SetCode` to DAT `LocationSetCode`.

Reject a partial code pair, a partial name pair, no pair, zero matches, or
multiple matches. A supplied code pair is authoritative and bypasses the REST
lookup; still let `core.data-loader` validate the final source against live
loader metadata.

For `OrgUnitClassification.Status`, preserve a supplied valid status. If no
status is supplied, default it to `A`. Do not apply `Status` to the
`Organization` row unless the live, operation-specific template requires it.

## Reference lookup access denial

HTTP 403 from `locationsLov` is a non-error `unverified_forbidden` warning
under [reference resolution](../ora-resource/ora_reference_lookups.md#reference-lov-http-403).
Preserve input and continue independent checks without a validation error,
token refresh, retry, fallback endpoint, or a dependent gate failure solely for
this response. Do not use partial results or guess location codes. Missing
required location codes remain a separate source-readiness gap before DAT
preparation or preview. Restore authorized access to resume location resolution,
or revalidate a newly supplied complete explicit location code pair. Metadata
and supplied HDL key validation remain mandatory.

## Intake and source preparation

1. Establish create, update, inactivate, or supported date-effective operation,
   target environment, and task context. A request to create a source is not
   authorization to load it.
2. Collect the beneficiary organization name, effective date, explicit status
   when it differs from the default, and one complete location input pair. For
   name-based location input, use the effective start date for the `locationsLov`
   lookup. Use supplied HDL keys and effective-date intent for update or inactivation; do not look up existing records.
3. Generate and inspect the `Organization` DAT template with
   [core.data-loader](../../../../../../core/data-loader/SKILL.md). Preserve its
   section and attribute order. Stop on missing, ambiguous, or incompatible live
   metadata; do not fall back to another HDL object or a direct REST write.
4. Write date values as `YYYY/MM/DD`. Always apply
   `ClassificationName=Beneficiary Organization` to both applicable sections before
   metadata validation. Do not ask for `ClassificationCode`. Apply the `A` status
   default only in `OrgUnitClassification` when status was omitted.

## Validation before approval

- Require metadata-valid supplied HDL keys and the fields that live metadata
  requires for the selected operation. Never invent identifiers, effective
  dates, or EFF values; request only missing required business input. Apply the
  fixed classification name without requesting a classification code.
- Verify that an `Organization` MERGE row and at least one operation-required
  `OrgUnitClassification` association are present when the template requires
  them. Validate section names, metadata order, row width, delimiters, dates,
  and field lengths with core.
- Reject a source or prepared DAT archive that includes an `OrgInformation`
  `METADATA` or `MERGE` section.
- Validate `ClassificationName=Beneficiary Organization` through current loader metadata in
  both applicable rows. Do not populate or request `ClassificationCode`.
- Preserve a supplied `OrgUnitClassification.Status`; otherwise emit `A` in that
  association. Reject a status that current metadata does not support rather
  than silently changing it.
- For location, use an explicit complete `LocationCode`/`LocationSetCode` pair
  unchanged, or map a single exact effective-dated `locationsLov` match. Never
  combine explicit and derived values or choose among multiple matches.
- For updates and inactivations, validate supplied HDL keys and effective-date intent without an existing-record lookup. Do not use HDL `DELETE` unless the live contract
  explicitly supports the requested operation and approval covers it.

## Submission, results, and recovery

Before Core Data Loader handoff or preview, follow the
[Name recommendation contract](../ora-resource/ora_design_enforcement.md).
For Create or an edit explicitly changing Name, validate uniqueness only within
user input. Record the displayed recommendation and Apply, Keep as configured,
or Skip. Apply changes only exact displayed selected values and revalidates
them, including corresponding association name references. Keep as configured
and Skip retain submitted values. Permit explicit acceptance of any remaining
warning; show a fresh warning only when final evidence has not already been
acknowledged. Duplicate input names do not block load after that explicit
decision. Never invent naming patterns or business values. Supplied HDL keys and mandatory metadata validation remain required.

Use `core.data-loader` for source conversion, schema validation, immutable
archive preparation, approval binding, upload, and status retrieval. Present the
approved archive only after all validation checks pass; source, environment, or
operation changes require fresh validation and approval. Do not bypass core with
a direct REST write.

On input or metadata errors, identify the field and row, correct the source, and
restart validation. On authentication, authorization, transport, or process
failure, follow core's bounded recovery policy. Do not automatically resubmit a
mutation, roll back successful rows, or substitute a different business object.
