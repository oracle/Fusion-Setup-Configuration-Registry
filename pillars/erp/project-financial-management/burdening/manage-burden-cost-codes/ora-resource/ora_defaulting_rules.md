# Burden Cost Code Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| IndCostCode | No default; preserve exact supplied identity | Every request | No | |
| StartDateActive | Current business date in the confirmed workflow business IANA timezone from one aware batch capture; freeze and serialize explicitly | Create start omitted only; supplied valid dates win; omitted update start is preserved | No | resolve_burden_code_start |
| ReportDirectFlag | Explicit N for omitted or empty input; reject explicit null | Create | No; preserve supplied Y or N | |
| Description, ExpenditureTypeName, EndDateActive | Empty CSV cells for omitted, empty or null create input; retain original presence in memory | Create | No | |
| All six native fields | Copy the verified baseline for omission; overlay validated replacements; serialize an explicit Description, EndDateActive or ExpenditureTypeName clear as an empty CSV cell in the complete six-column row; never default preserved reporting to N or preserved start to today | Update with unchanged identity | No | find_burden_cost_code_by_exact_code |

N is an FSCR create normalization consistent with the entity default; it is
serialized explicitly, so no importer omission default is assumed. Do not apply
an unobserved entity current start date: the native database-time expression
is development research, not an executable runtime acquisition contract.
The researched common native import preprocessing maps an empty expenditure
name to a null internal type ID. This branch is not create-only. The supported
assisted mapping uses a native empty optional cell, never a literal null,
sentinel, ID column or XML edit. Verify every cleared field after terminal import
through an independent populated export and six-field comparison, together with
terminal status and row-error checks.
Before native source preparation, Codex must complete the supplied nonempty
type's reference checks through verify_burden_expenditure_type in
ora_reference_lookups.md. Follow that resource's documented public framework
workflow and Codex match/classification directives; do not call internal Python
functions directly. Native entity validation is an additional server-side check.
An unresolved supplied name must never be converted to an empty CSV cell.

Normalize unambiguous input dates to YYYY/MM/DD only against a matching current
native template/export. Preserve the calendar date and disclose normalization.
Do not transform a name, infer a processing method, or invent optional values.
Omitted update inputs are copied from the baseline, so a blank optional cell is
either a known preserved blank or an explicit clear. Retain that provenance;
do not rely on importer omission to preserve a nonblank value.

For create, retain and serialize a supplied valid date, otherwise consume
resolve_burden_code_start under the Business-date policy below. Missing required
timezone/capture context needs clarification. Invalid/empty/null starts cannot
default. For compare, do not inject a create default. For update, start-date omission
preserves the verified saved value.

For update, copy the complete six-field baseline into a business desired row,
then overlay the input owner's preserve/replace/clear intent. Preserve known
baseline blanks for omitted fields; a requested optional clear is a distinct
desired blank. Keep field presence alongside the
row. Require a valid effective start; compare dates only when the desired end is
nonblank. The native identity remains the exact original IndCostCode. Consult
the design owner's intent, identity and preservation gates before creating any
native source. This is client-side preservation, not reliance on importer omission.

The complete desired row represents the requested final business state, not a
guarantee that the native importer can apply its date transition. Pass the saved
and desired date values to the design owner's date-transition capability gate
before serialization. Do not synthesize intermediate rows or change either date
to make a held request importable. Optional-clear mapping remains unchanged.

Apply serialization/defaults before the executor captures source records. Task
rule results cannot rewrite captured data; cancel and restart corrected input
rather than changing values after preview.

## Business-date policy

Codex applies this local defaulting directive using the selected workflow's
confirmed business IANA timezone from an approved project/user decision.
This uses the same FSCR policy as Manage Burden Cost Bases. A client locale,
browser observation, attachment assertion or host timezone is not confirmation.

Preserve an explicit valid calendar start date without a timezone lookup.
For an omitted create start, capture one timezone-aware instant for the whole
batch before original source preparation. Convert it to business_timezone and
take that calendar date. Ordinary standard-library date/time and IANA timezone
utilities may implement this Codex directive; never import/call internal
framework Python functions or invoke an offline task helper for this default.
Require a valid named IANA timezone and an aware captured_at; never interpret a
naive timestamp or silently substitute the workstation timezone.

Retain business_date, native_date, provenance, business_timezone and captured_at
as task context, not CSV columns. Serialize native_date as YYYY/MM/DD against
the task's date contract. Validate the final start/end interval before source
capture. Freeze the date through packaging, preview, approval and resume;
crossing midnight never rewrites a pending source. Intentional re-preparation
uses a new capture and fresh validation/preview/approval. During Task Hook use
the already frozen captured rows, never recalculate or rewrite their date.

Missing/invalid timezone or capture blocks only rows needing the default;
request the missing context or an explicit business date. Explicit blank, null,
clear or invalid starts are not omission and remain invalid. An omitted update
start, where updates are supported, preserves the verified saved value.

This is an FSCR business-date policy, not proof of the target UI's
database/session-derived date or native importer defaulting. Do not copy a
development UI date, hard-code an offset, use HTTP Date, or add a browser,
REST or SQL clock read. A defaulted business date never proves target-clock
alignment for reference effectiveness; retain those independent source gates.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BCC.DEFAULTS | step | 40 | apply_default | proven->BCC.DESIGN;unknown->BCC.ISSUES | BCC.DEPENDENCIES | stop | Create defaults, comparison state or unchanged-code update preservation |
