# Collections Lookups reference evidence

Run Book owns business input/orchestration and core.data-loader owns immutable package processing, preview, approvals and every Fusion mutation. These rules do not authorize a direct write. Source IDs resolve in ora_input_validation.md.

## Reference evidence review

This node evaluates evidence already obtained through the active routed workflow;
it performs no network operation. Fusion is authoritative for configured values,
ownership, privilege and saved state. The approved task wrapper performs only
the source-backed deterministic scope and scalar checks locally. Missing target
evidence is not a successful zero-match and cannot authorize a mutation.

| Reference | Source-backed mechanism | Required evidence | Failure boundary |
|---|---|---|---|
| Parent type/view | Core Generic Lookups collection GET; LookupTypeFinder with LookupType/ViewApplicationId; full paging and returned item/child links | Exact existing type/view and independently verified IEX owning application/module; current configuration, selected actor and task applicability | Absent/ambiguous or foreign parent stops; never construct opaque IDs, infer ownership from view/prefix, or treat SECURE as permission |
| Code and set | Code key type/code/view/SetCode; FSM import resolves SetCode through SetIdLookupVO on fnd_setid_sets_vl | Complete target-bound existing/absent code evidence and exact set association; same-task export alone excludes seeded rows | No match in a filtered export does not prove absence. Missing set yields import warning/removed row. Do not choose first among ambiguous sets |
| Translations | Nested LookupGenericTranslationVO/EO; parent qualified keys plus Language; SourceLang required on create | Exact available Oracle language identifiers in selected parent/set; existing languages preserved | US/KO in a source export are observations, not universal defaults; new/unavailable language must be qualified |
| DFF | Code VO/EO AttributeCategory and Attribute1..15 | Requested context and segment/value-set mapping on target | Keep conditional fields evidence-unresolved; do not infer business meaning from generic AttributeN |
| Definition-only context | Type module, configuration, security and reference group | Preserve existing definition rows; refresh target context | Definition create/update and delete remain unqualified; package presence is not write authority |

## Receipt contract

For each requested code or translation operation, supply one target-bound
prerequisites entry with resolver CLOOK_TARGET, entity, status satisfied and an
evidence object containing reviewed=true, environment, release, baselineSha256,
exact targetKey, parent (LookupType, ViewApplicationId, ApplicationShortName,
CustomizationLevel), SetCode, setVerified=true, codeExists and actor. Parent
ownership must be IEX; exact reference-set association must be independently
verified. Updates require an existing code. For Extensible parents an update
also needs the code creator, and seeded codes cannot be modified. Translation
evidence additionally names the available Language and SourceLang. Review the
real routed source evidence under the project: a fabricated receipt or reviewed
flag is not authority. Receipts carry no approval. Target/baseline/context drift
invalidates them. Only requested changes need new reference checks; preserve
unrelated rows and omitted references without imposing this task's input rules.

## Capability limitations

Code set-context completeness, translation availability, private taxonomy/PVO,
configured DFF, definition security and reference-group contracts still have
explicit qualification gaps in the project register. Apply a gap only to the
requested field/operation. Unrequested definition/DFF gaps must not remove
supported ordinary code updates. Missing hard identity/permission evidence
stops execution; governed application validation cannot waive those controls.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CLOOK_REFS | step | 2 | evaluate_result | success->CLOOK_DEPENDENCIES;failure->CLOOK_ISSUES | CLOOK_INPUT | stop | Review fresh applicable target-bound evidence; no network operation in this node |
