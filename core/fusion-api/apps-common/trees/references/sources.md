# Evidence and conflicts

Authoring review: 2026-09-13. Reference cleanup: 2026-11-20.
This register lists public Oracle functional guidance and explicit user
requirements. Public functional guidance does not establish REST write contracts;
execution still requires the target evidence and workflow prerequisites.

## Sources

| ID | Title / version | Local knowledge and source locator |
| --- | --- | --- |
| U1 | Explicit user creation/default requirements, 2026-09-13, 2026-09-16, 2026-09-17 and 2026-09-18 conversations | trees.md, workflow and planner: generated version IDs omitted, date defaults, compound sequencing, Draft creation defaults, parameter tuple comparison, separate source-member validation, and generated-node read-back mapping. User authority, not a claim of Oracle source wording. |
| O1 | Implementing Applications, Chapter 19 Trees, 26C | trees.md functional/validation summary. 25D starting page reviewed; 26D page could not be retrieved, so 26C is latest confirmed accessible edition. |

O1 topics reviewed: Overview of Trees; Tree Structures; Guidelines for Managing
Tree Structures; Guidelines for Defining the Tree Structure; How Trees and Data
Sources Work Together; Guidelines for Specifying Data Sources for Tree Structures;
Tree Labels; Tree Nodes; Guidelines for Managing Trees and Tree Versions; Tree
Structure Audit Results; Tree Version Audit Results; Copy, Audit, and Flatten
Tree Versions Using a Scheduled Process. Full public URLs are unnecessary at
runtime; maintainer discovery can use docs.oracle.com with exact guide/topic
names and release. The release label is provenance, not a hardcoded runtime URL.

## Dispositions

| Conflict or requirement | Disposition / confidence / live prerequisite |
| --- | --- |
| TreeVersionId mandatory in generic metadata | U1 create-only exception: omit and capture response; high-confidence explicit requirement. Existing-version actions still require identity. |
| Date defaults | U1: current plan date and 4712-12-31 only when absent; high-confidence explicit requirement. No PATCH defaults. |
| Draft validation/count defaults | U1: ChangedSinceValidation defaults to `"Y"` when omitted/null/blank; LevelCount and NodeCount default to 0 when omitted/null. Values are validated and preserved on create, never defaulted on PATCH. |
| Position-tree parameters and node lookup order | U1: a tree create needs complete parameter tuples. Compare them to every existing exact-structure tree before mutation; a mismatch blocks and no tree records assumed_correct. Validate source-member keys before mutation with the applicable existing source resolver. Validate generated node IDs after successful actions with the explicit HCM/FSCM endpoint mapping, without an HCM fallback to fndTreeNodes. |
| Creation status | U1 defaults DRAFT. No claim REST activation audits automatically. |
| Compound creation | U1: serialize only tree/Draft version in fndTrees, with parameters only when explicitly complete. |
| Nested descendants with generated parent IDs | U1 requires all nodes, including roots, through addValueTreeNode after TreeVersionId resolution in parent dependency order. |
| Nested Label meaning | FndTreeLabelVO creates association with TreeLabelId, not a new fndLabels definition. Compound definition creation unresolved. |
| Node reparenting | U1 (2026-09-22) requires reparenting after resolving the generated node IDs from the structure-selected LOV. Verify the target action and parameter contract before execution. |
| Label definition path | Provisional fndLabels preview only; target evidence required for execution. |
| fscmRestApi vs fndSetupApi | Requests and response links disagree. Do not follow cross-service links automatically; require target contract evidence. |
| Resource path construction | Base paths require target confirmation. No duplicated path emitted. |
| Node deletion path | Delete is blocked pending target contract evidence. |
| Item identity | Use exact identity and verified canonical links, not handmade keys. |
| Parameter resource links | Verify target link/resource before use; never substitute automatically. |
| Empty association/parameter update sections | No complete write contract; target evidence needed. Creation evidence exists independently. |
| Parameter reads | A no-body read uses GET; verify the target resource contract before execution. |
| One-root/one-active overview simplification | Detailed O1 validators condition on structure flags; those conditions govern. |
| Date and active-version validation | O1 coverage examples and detailed flags govern. |
| Structure endpoints, exact privileges, ESS job IDs | Not established. Use the routed structure evidence or manual handoff; do not ask for privilege attestation or guess identifiers. |
| Atomicity, direct PATCH transitions, automatic audit/flattening | Not established by creation examples; separate verification/outcomes required. |

## Capability status

Offline planner, defaults, validation and ID reconciliation are executable and
tested locally. Tree/Draft-version compound creation followed by dependency-ordered
root and descendant node actions, plus standalone version/node/association/parameter operations are
available through the gated shared-client workflow, subject to target contract
and explicit approval. A Draft version may be cloned with SourceTreeVersionId;
its copied nodes can be reparented through updateTreeNode using ParentTreeNodeId
after structure-selected LOV resolution. No live Fusion behavior has been
tested. Label definitions, delete operations, structures and automated
audit/activation/flattening remain conditional or blocked as described above.
