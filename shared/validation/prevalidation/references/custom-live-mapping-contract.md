# Custom scope to live identity resolution

This local validation adapter covers every custom offering, functional area,
feature and task identity selected for prevalidation, including non-`CUSTOM_`
overrides and native tasks associated with a custom grouping. It does not edit
catalogs, contact Fusion or confer execution permission.

This adapter is not part of current prevalidation and must not produce readiness findings in version `2.0`. Use it only for separately requested catalog reviews or reproducing historical assessments.

For a separate catalog review:

```bash
python3 shared/validation/prevalidation/scripts/resolve_custom_mappings.py --dry-run
```

Use `--selection path/to/selected-identities.json` for the selected scope and
dependency closure. The file is an array of exact contextual identities:

```json
[{"kind":"task","code":"CUSTOM_EXAMPLE","offering_code":"CUSTOM_GROUP","functional_area_code":"CUSTOM_AREA"}]
```

Keep native reused tasks in their custom context. Inventory does not match names
or infer a live counterpart. Selected features not represented as standalone
catalog rows must be supplied as explicit contextual identities to `resolve`;
their authoritative mappings use the same registry contract. No hardcoded
three-offering exception exists. Catalog-wide missing mappings are diagnostics;
only selected unresolved mappings affect the selected assessment.

The reviewed `custom-live-mappings.json` registry has version `1.0`, an owner,
and `entries`. Each entry has:

- `identity`: exact `kind` (`offering`, `functional_area`, `feature`, `task`),
  `code`, `offering_code`, `functional_area_code`; unused contexts are `""`.
- `mode`: `mapped`, `organization_only`, or `unresolved`.
- `targets`: one or more native identity objects for `mapped`; otherwise `[]`.
  Each target includes `offering_code` and the corresponding entity's code
  (`functional_area_code`, `feature_code`, `task_code`) when applicable. Retain
  area/feature context where needed to disambiguate a task relationship.
- `owner`, `source`, `rationale`: nonempty reviewed ownership, authoritative
  decision/source reference and applicability explanation.

`organization_only` excludes only that grouping's direct native-identity check;
it does not waive its children's mappings or live checks. Multiple entries for
the same contextual identity are ambiguous; never select one by file order.
One mapping entry can explicitly enumerate several live contexts.

The initial registry deliberately contains no asserted mappings: repository
organisation alone does not establish authoritative native equivalents. Owners
must supply reviewed decisions. Until then the resolver reports each affected
identity as missing, with owner and next action. This is a framework evidence
gap, never proof of missing licensing, registration, access or enablement.

For new reports containing custom scope, persist `custom_mapping_evidence` as
`{"selected_identities": [...], "registry": { ...reviewed registry snapshot... }}`
in readiness JSON. Use the resolver's `checks` (or `findings(resolution)`) for
missing, unresolved and ambiguous selected mappings. Append these required
`catalog_readiness` findings to the normal seven-category assessment and
recalculate the decision. The renderer recomputes the snapshot and rejects an
unresolved mapping without its required REVIEW NEEDED finding. It does not read
the current registry when rendering historical evidence. Older reports without
the extension remain valid; the new-workflow coordinator must supply it.

Resolved entries do not produce a live PASS. Use their native targets through
the already-declared FSM/BOSS GET routes, then verify identities, relationships,
pagination and enabled state. Keep original scope, live targets and provenance
in evidence. Unsupported reads and unresolved mappings retain scoped findings
and the existing explicit override workflow. Do not substitute tasks or call a
different execution route.

Exit codes: `0` all selected mappings resolved, `2` review needed, `1` malformed
registry/selection/catalog input. Default and `--dry-run` modes never write.
