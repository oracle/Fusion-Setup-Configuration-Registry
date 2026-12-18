# Resource Class Design Enforcement

## Design Rules

For a spread request, apply spread eligibility/preservation independently to every requested seeded class, validating the full batch before artifact preparation. For an additive seeded-class request, resolve exactly one new child independently and preserve the complete parent/all current children. Unrequested classes and all unrequested values must remain unchanged. Existing expenditure-row updates/removals, unrequested parent mutations, material changes and mixed requests remain blocked.

| Applies When | Severity | Required Lookup | What Blocks Preview | Fix Allowed? | User Guidance |
|---|---|---|---|---|---|
| Class identity | Blocker | inspect_resource_class_artifacts | Request to create, rename or delete a seeded class, duplicate a class in a batch, modify translations or change hidden enable/disable/cost-type fields | No automatic correction | Spread assignments for one to four distinct existing classes, or one separate additive association |
| Spread change | Blocker | inspect_resource_class_spread_curve_artifact | New curve not uniquely identified, dates malformed/reversed, supplied qualified date fails eligibility, or reference evidence unavailable | Resolve exact reference; absent caller date explicitly defers current eligibility to existing native FSM validation | No guessed clock or verified-eligibility claim; do not transfer another class's inactive-curve exception |
| Material references | Blocker | inspect_resource_class_artifacts | Any requested material-reference change; runtime reference and usage adapters not enabled | Preserve existing values or return unsupported scope | Spread or additive seeded-class only; no usage-lock waiver |
| Additive seeded-class association | Blocker | resolve_expenditure_association | Missing or ambiguous unit/type, inactive or unimplemented unit, unresolved organization effectivity outside the seeded fallback, wrong transaction set, no class-appropriate linkage, existing class/unit pair, unknown field or master creation | Resolve explicit existing references and new pair; no automatic substitution | Append exactly one qualified child; do not require this resolver on spread requests |
| Existing expenditure preservation | Blocker | inspect_resource_class_artifacts | Changed or missing existing child, replacement/removal, other-parent mutation or duplicate pair | Rebuild preserving every current selected child | Spread does not need an expenditure change; additive flow never edits existing children |
| Presence and preservation | Blocker | inspect_resource_class_artifacts | Clearing/removal/retirement without enabled native semantics, unrequested baseline drift, or header/metadata changes | Regenerate a preserving artifact | No deletion from omitted children or blank references |
| Native update scope | Blocker | inspect_resource_class_artifacts | Proposal differs from the expected exported or seeded parent groups and children beyond the requested spread Names or one resolved additive child; metadata/header changes or unrequested/no-op parent included | Rebuild all complete changed groups plus requested deltas | One ZIP with each changed keyed group; no partial/replacement child set or mixed spread/additive delta |
| Repeat spread request | No-op | inspect_resource_class_artifacts | Requested and preserved spread values already match complete current evidence | Exclude each no-op group from a mixed import; all-no-op returns without artifact/import | Preserve inactive current curves only for their own no-op class; existing additive pair instead blocks, never upserts |

An advisory maintenance window may be chosen for otherwise valid material changes. It never overrides a usage restriction and is not a mandatory gate.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_resource_class_artifacts | Identity, package preservation and repeat comparison | Complete current schema and parent/child baseline | ora_reference_lookups.md |
| inspect_resource_class_spread_curve_artifact | Requested spread-curve change | Unique current target curve, canonical name/code and effective dates | ora_reference_lookups.md |
| resolve_expenditure_association | One new seeded-class/unit association only | Exact qualified org/implementation/transaction-set/type linkage and membership; resolved native child date | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFRC.DESIGN | step | 60 | design_enforcement | passed->PJFRC.HANDOFF;blocked->PJFRC.ERROR | PJFRC.DEFAULTS | stop | Enforce selected spread delta or additive seeded-class delta, uniqueness and full preservation; no mixed operation |
