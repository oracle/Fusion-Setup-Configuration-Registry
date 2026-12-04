# Client-Side Input Validation

Sources: [Manage Special Handling Types — Oracle Procurement 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/manage-special-handling-types.html); [Create one special handling type — Oracle Procurement 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-specialhandlingtypes-post.html); developer-provided
AC: Manage Special Handling Types, page 1 (type/code uniqueness and input fields).

## Scope

Apply only basic checks to the supplied input records. Use the business-facing
attribute labels below. Required fields apply to new records; an update may
omit unchanged fields. Validate any supplied field without inserting missing
values, truncating text, or changing the supplied display selections. Whitespace
alone is blank. Measure maximum length on the supplied string.

Description is optional under the REST field contract; the acceptance criteria
list it as an input but do not expressly require a value.

The UI field `Code` maps to Data Loader attribute `SpecialHandlingTypeCode`,
whose display label is `Special Handling Type Code`. Preserve the supplied code.
For every Boolean field, use lowercase `true` or `false` when serializing to
text in a workbook or loader artifact. JSON input uses Boolean literals, not
quoted strings; the Boolean value must be preserved.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Type identity | Special Handling Type and Code | Stop preparation and identify each missing field | Supply nonblank strings | A create record is supplied | |
| Context selections | Header Context and Line Context | Stop preparation and identify each missing field | Supply nonblank display selections | A create record is supplied | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Special Handling Type | Require a nonblank string of at most 30 characters | The field is supplied | |
| Code | Require a nonblank string of at most 30 characters | The field is supplied | |
| Description | Accept an omitted, null, or empty value; otherwise require a string of at most 240 characters | The field is supplied | |
| Header Context | Require a nonblank string of at most 80 characters; preserve the display selection | The field is supplied | |
| Line Context | Require a nonblank string of at most 80 characters; preserve the display selection | The field is supplied | |
| Requires Single Supplier | Require a boolean true or false; reject null or other types | The field is supplied | |
| Batch-local identity uniqueness | Reject repeated nonblank Special Handling Type values or Code values within the supplied batch using exact string comparison | More than one record is supplied | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| The supplied record fails a required, type, length, or batch-local duplicate check | Local input is invalid | Return the field and correction without a Fusion call | |
| A check requires existing Fusion data or valid flexfield selections | The check belongs to the backend | Preserve input for the approved Data Loader workflow; do not perform a local or live lookup | |
| Basic checks pass | Local input shape is acceptable | Apply the client-side code-prefix rule and requested default | |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SHT.VALIDATE_INPUT | step | 10 | validate_input | valid->SHT.CHECK_CODE_PREFIX;invalid->RETURN_ISSUES | none | stop | Supplied records require basic client-side input validation |
