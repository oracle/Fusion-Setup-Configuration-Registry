# Workbook input contract

Provide the user an environment-generated XLSX before requesting values. The single
Product Codes sheet has row 4 headers and row 5 onward for input; 200 styled rows are a
convenience, not a Fusion volume limit. Additional literal rows in the same
columns are parsed. Blank rows are ignored. Keep text identifiers as text to
preserve leading zeros.

Use a grayscale presentation: Arial 11-point text, a dark gray title with white
16-point bold text, light gray bold headers, and white input cells with thin
gray borders. Preserve this style in both environment-generated workbooks and
the portable starter asset.

| Sheet | Inputs | Behavior |
|---|---|---|
| Product Codes | Lookup Type, Lookup Code, Reference Data Set Code, Meaning, Description, Enabled?, Start Date, End Date, Display Sequence, Tag | Meaning is required for a new code. Identity is always required. Blank update values preserve existing values |

Lookup Type options are the currently available, explicitly scoped product-code
types. Reference Data Set options come from the current compatible environment
set, not a bundled COMMON literal. The reviewed standard lookup view permits
SetId zero; obtain its actual SetCode from the environment. The source UI may
display a broader LOV, but preflight must enforce set/view compatibility.
Enabled Yes/No is a fixed entity enumeration.

Select an existing destination lookup type. This workflow cannot create types or
edit their labels. Reject legacy Lookup Types worksheets and nonempty or
malformed normalized type rows; never silently discard them. Both parent CSV
members remain header-only. Refresh references for the selected existing types. Missing, disabled, foreign-module or
ambiguous prerequisites are never silently created or replaced.

The parser rejects executable formulas, errors, macros, embedded objects,
external relationships, unsafe archive paths, duplicate/unknown headers,
unexpected sheets and populated cells outside input/helper columns. X:Y are
literal hidden dropdown helpers and never accepted as destination authority.
Dates accept real YYYY-MM-DD text or native whole-day Excel dates. It supports
the 1900 and 1904 date systems and rejects Excel's fictitious 1900-02-29.

Reference collection reads the selected profile once into memory and retains
separate pinned standard and BOSS scopes for all pages and permitted auth
recovery. Editing the properties file does not rebind an in-progress run.
Captures require a new directory below the literal selected project's exports
directory. Reject linked project/export/output paths, traversal, existing
capture files and directory replacement; do not redirect diagnostics after a
path failure. Secure no-follow directory-handle APIs are required. A platform
without them stops before authentication or network requests.

Updates require a fresh export-backed row. Text edits additionally require an
explicit source language and an unambiguous exported source-language group;
independent translations remain unchanged. Do not accept Clear, code/type/view/
set identity changes, independent translation or DFF rows, audit fields,
security settings or configuration-level overrides.

Return row/field issues and let the implementor correct the workbook. Never
truncate input, silently discard requested changes, or treat an edited dropdown
list as fresh lookup proof. References expire after one hour and are refreshed
before candidate preflight.
