# Account Hierarchy FBDI Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Import candidate | One direct FBDI CSV or ZIP candidate, or one generated-source hierarchy candidate | Stop before package creation | Provide one supported source and identify it as authoritative when more than one source is supplied | Always |  |
| Generated hierarchy metadata | Value Set Code, Tree Code, Tree Version Name, Tree Version Start Date, and optional Tree Version End Date | Stop before CSV preview | Provide the missing metadata | Controlled prose, Markdown table, or image/screenshot input |  |
| Controlled prose | Explicit root, reports-to, and optional label statements | Stop before CSV preview | Rewrite ambiguous statements as explicit node-to-parent statements | Controlled prose input |  |
| Markdown adjacency table | Node, Parent, and optional Label Short Name columns | Stop before CSV preview | Provide a table with the required headings and one node per row | Markdown table input |  |
| Visual outline or grid | One readable hierarchy node per populated row with a resolvable relative column position; headerless grids may skip columns | Stop before CSV preview | Correct ambiguous rows or provide an explicit Node/Parent table; missing headers alone do not block a resolvable layout | Image or screenshot input |  |
| FBDI row shape | Ten CSV fields in the documented position order, with an optional blank trailing field | Reject malformed CSV | Correct the CSV shape, then apply the remaining task checks | Supplied CSV data rows, or generated rows after CSV creation |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| CSV width | Accept exactly 10 fields, or 11 when field 11 is blank after trimming. Reject other populated overflow fields. | Every data row |  |
| ZIP member selection | Select exactly one case-insensitive GlSegmentHierInterface.csv. Ignore GlSegmentValuesInterface.csv; reject no hierarchy member or multiple hierarchy members. | ZIP input |  |
| Safe archive | Reject absolute, drive-qualified, traversal, encrypted, or duplicate-path members and unsafe archive sizes or compression ratios. | ZIP input |  |
| Value Set Code | Require a nonblank value of at most 60 characters. | Every data row |  |
| Parent root marker preservation | Preserve the supplied Parent field verbatim. In particular, keep the literal None root marker as None; do not replace it with blank, and do not replace blank with None. | Every data row |  |
| Tree and version identity | Require nonblank Tree Code and Tree Version Name. | Every data row |  |
| Effective dates | Require a valid Tree Version Start Date; accept an optional valid Tree Version End Date only when it is not earlier than the start date. Accept YYYY-MM-DD or YYYY/MM/DD. Preserve supplied CSV bytes, including date spelling; format dates as YYYY/MM/DD only when generating a CSV from a reviewed source. | Supplied data rows or generated hierarchy metadata |  |
| Value and Parent | Require a nonblank Value. Require Parent to be either the literal None root marker or a nonblank value. Resolved length checks run in Dependency-Aware Validation after the reference lookups. | Supplied CSV data rows |  |
| Level | Require an integer from 1 through 31. | Every data row |  |
| Sort Order | Allow blank. When supplied, require a positive integer. | Every data row |  |
| Source authority | Reject a request that supplies both a direct FBDI artifact and a generated-source hierarchy without identifying the authoritative source. | Every mixed-source request |  |
| Generated node identity | Treat every generated node as text; reject duplicate nodes, more than one parent for a node, and a missing in-hierarchy parent. | Every generated-source hierarchy |  |
| Generated graph | Reject a cycle or a path with more than 30 parent edges. Do not cap or compress levels. | Every generated-source hierarchy |  |
| Visual row shape | Reject an unreadable hierarchy node, more than one hierarchy node in a visual row, or an ambiguous relative column position. Metadata and headers are not hierarchy nodes. | Image or screenshot input |  |
| Headerless visual parent inference | Process node rows top to bottom using an active ancestor chain. Before each node, remove active nodes in the same column or farther right. Its parent is the rightmost remaining active node to the left; then add the current node to the chain. A node in the leftmost occupied hierarchy column is a root; a node in any other column without an active ancestor is a missing-parent blocker. Allow empty column gaps and fixed far-right detail columns; never attach an earlier row to a later node. Derive visual depth from parent links, not column distance. Retain source positions and confirm the inferred tree and table before CSV generation. Do not infer ParentN positions or FBDI levels from unnamed columns; use the existing generated-level calculation after exact value lookups. | Headerless image or screenshot with one hierarchy node per populated row |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Exact reference lookups have completed for a direct or generated hierarchy | Value and every nonroot Parent must fit the resolved MaximumLength; generated root markers are excluded from the Parent length check | Continue to dependency readiness when valid; otherwise report the affected node and stop without rewriting the source | resolve_value_set_by_exact_code |

HIER.VALIDATE_INPUT owns Required Groups and Field Validation for supplied
inputs only; it does not invoke reference lookups, suggest labels, require
review confirmation, or inspect loader approval. HIER.VALIDATE_RESOLVED_INPUT
owns Dependency-Aware Validation and consumes the prior lookup evidence
without making a second request. Generated label rules belong to defaults and
design enforcement; generated review confirmation belongs to design enforcement.
Validate generated CSV shape during package preparation after those stages.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HIER.VALIDATE_INPUT | step | 1 | validate_input | valid->HIER.RESOLVE_VALUE_SET;invalid->HIER.FAILED | none | stop | A direct FBDI or generated-source hierarchy candidate is supplied |
| HIER.VALIDATE_RESOLVED_INPUT | step | 4 | validate_input | valid->HIER.CHECK_DEPENDENCIES;invalid->HIER.FAILED | HIER.RESOLVE_HIERARCHY_VALUES | stop | Exact value-set and hierarchy-value lookup evidence is available |
