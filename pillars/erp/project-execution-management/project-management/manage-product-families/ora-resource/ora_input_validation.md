# Product Families Inputs

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPF.INPUT | step | 10 | validate_input | valid->MPF.BASELINE;invalid->MPF.ISSUES | none | stop | Every request and all proposed rows |

## CSV Column Intent Resolution

Accept prompt text, CSV or XLSX as input. Collect the same two business values
from every supplied row or prompt turn, then construct the native FSM source
using its downloaded headers and metadata. A spreadsheet is input, not an
alternate import route. Match columns by meaning; preserve the native order.

| CSV Column | User Intent |
|---|---|
| PJT_PROJECT_PRODUCT_FAMILY.csv.ProductFamilyName | Product family name or business-facing label; separate from its code |
| PJT_PROJECT_PRODUCT_FAMILY.csv.ProductFamilyCode | Product family code, short identifier or code for the PJT family; not a product code or generated numeric ID |

## Native CSV Contract

The downloaded task template has these exact headers. The two business input
columns are Name then Code; metadata lists the attributes in a different order.
Use CSV header order for serialization and attribute names for meaning.

| Member | Exact Header Order | Handling |
|---|---|---|
| PJT_PROJECT_PRODUCT_FAMILY.csv | ProductFamilyName,ProductFamilyCode | Header-bearing main member; exactly two text columns |
| PJT_PROJECT_PRODUCT_FAMILY_TRANSLATION.csv | PJT_PROJECT_PRODUCT_FAMILY.ProductFamilyName,Language,ProductFamilyName,SourceLang | Preserve the template's header-only member when no translation change is requested; no extra business input or language lookup |
| ASM_SETUP_CSV_METADATA.xml | Native task metadata, not a CSV header | Preserve unchanged and bind to PJT_MANAGE_PRODUCT_FAMILIES |

The template reports build 11.13.27.04.0. This is package-reported information,
not a live-import acceptance result. The raw package remains in the project's
untracked exports directory; reusable examples contain synthetic values only.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Product family | ProductFamilyCode and ProductFamilyName | MPF.MISSING_INPUT | Ask only for the absent family code or name | Each proposed family | |
| Task context | Selected target, exact task and create or explicit update intent | Use the active workflow context | Keep source and export bound to this task and target | Every request | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Two text fields | Code and name are nonempty text; target-generated IDs are not input | Each row | |
| Code length | Maximum 30 characters after native code normalization; report the actual overlength value without truncating | ProductFamilyCode | |
| Name length | Maximum 80 characters; preserve the supplied text without truncating | ProductFamilyName | |
| Native code normalization | Trim surrounding whitespace and uppercase before serialization and duplicate comparison; show the canonical code in the candidate | ProductFamilyCode | |
| First character and patterns | No letter-first, alphabetic-only, underscore-prefix or other regular-expression restriction is established for these fields; do not invent one | Text validation | |
| Duplicate input code | Compare canonical codes across all CSV rows, XLSX sheets/rows and accumulated prompt records; report all repeated row locations, even when the names agree | Multiple rows | |
| Duplicate input name | Compare exact supplied names independently of code and report repeated row locations; no first-row/last-row choice or silent dropping | Multiple rows | |
| Same request in different inputs | Combine the supplied records before duplicate checks; a repeated family is not made distinct by another file or prompt turn | Mixed input sources | |
| Native source shape | Use the actual task template or populated export headers and metadata, preserving quoted text and unrequested package content | FSM source preparation | |

## Identity and Presence

ProductFamilyCode is the migration identity. Creating a different code with an
existing name is a duplicate-name conflict, not an update. An explicit name
update retains the original code and compares against every other exported
family. Do not turn a code change into a new family or overwrite implicitly.
No name or code is generated from the other field.
