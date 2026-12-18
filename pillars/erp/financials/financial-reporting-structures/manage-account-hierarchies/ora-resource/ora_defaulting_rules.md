# Account Hierarchy FBDI Defaults

## Standard Defaults

Apply generated defaults only to generated-source rows after reference lookups.
For direct CSV or ZIP input, validate the supplied contract and preserve bytes;
do not populate empty optional fields or rewrite dates, levels, labels, or order.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CSV file name | GlSegmentHierInterface.csv | Creating a hierarchy package | No |  |
| ZIP file name | glsegmentvaluesandhierarchy.zip | Creating a hierarchy package | No |  |
| CSV encoding | UTF-8 without a byte-order mark | Creating a hierarchy package | No |  |
| CSV header | Absent | Creating a hierarchy package | No |  |
| Status code | NEW | core.data-loader FBDI control-file processing | No |  |
| Object version number | 1 | core.data-loader FBDI control-file processing | No |  |
| Load request and audit columns | Assigned by core.data-loader | core.data-loader FBDI control-file processing | No |  |
| Tree Version End Date | Blank | Source row leaves position 5 empty | Yes |  |
| Label Short Name | Blank | Source row leaves position 9 empty | Yes |  |
| Sort Order | Blank | Source row leaves position 10 empty | Yes |  |
| Generated root marker | None | Creating a CSV from a controlled prose, Markdown table, or image/screenshot hierarchy | No |  |
| Generated FBDI Level | 31 minus the explicit ParentN template position; Value maps to 31 | Creating a CSV from a visual template with Parent columns | No |  |
| Generated Root Starting Level | For each root's tree, calculate D as the maximum Generation From Root among exact SummaryFlag Y nodes, with the root at generation 0. Starting Level is 30 minus D when no summary positions are supplied. Supplied summary positions instead anchor Starting Level as resolved Level minus Generation From Root; all anchors in that tree must agree and leave every calculated summary level within 1 through 30. | Generated-source tree containing summary values after exact SummaryFlag lookups; reserve Level 31 for current or future detail values without generating placeholder rows | No | resolve_hierarchy_value_by_exact_value |
| Calculated generated summary FBDI Level | Root Starting Level plus Generation From Root | Generated-source value with exact SummaryFlag Y and no supplied Level or Template Position; use the same root starting level across all branches, including childless summary nodes. Do not calculate levels separately from each node's Height To Leaf. | No | resolve_hierarchy_value_by_exact_value |
| Calculated generated detail FBDI Level | 31 | Generated-source value with exact SummaryFlag N and no supplied Level or Template Position | No | resolve_hierarchy_value_by_exact_value |
| Generated Label Short Name | Parent plus 31 minus FBDI Level | Creating a CSV from an unlabeled generated-source value with SummaryFlag Y and Level 1 through 30 | Yes | resolve_hierarchy_value_by_exact_value |
| Generated Label Short Name with prefix | User-provided label prefix plus 31 minus FBDI Level | Creating a CSV from an unlabeled generated-source value with SummaryFlag Y, Level 1 through 30, and a label prefix | Yes | resolve_hierarchy_value_by_exact_value |
| Generated non-summary label | Blank | Creating a CSV from an unlabeled generated-source value with SummaryFlag N | Yes | resolve_hierarchy_value_by_exact_value |
| Generated Sort Order | Blank | Creating a CSV from a normalized hierarchy | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HIER.APPLY_DEFAULTS | step | 6 | apply_default | applied->HIER.ENFORCE_DESIGN;invalid->HIER.FAILED | HIER.CHECK_DEPENDENCIES | stop | Dependencies are ready; direct input passes unchanged and generated-source defaults are applied before review |

## Local Calculation Helper

Use `../scripts/prepare_account_hierarchy.py --request - --dry-run` after exact
lookup evidence is available, following `../references/local-preparation.md`.
It implements these defaults and returns the complete ordered review without
creating a CSV. It does not fetch or authenticate lookup evidence. Render its
tree and review rows together for the existing confirmation; preserve supplied
positions and labels. During Core task validation, consume captured evidence
and these rules without rerunning preparation or creating files.
