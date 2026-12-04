# Burden Structure Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and identity | Require a previously absent name and a create request; refuse existing-row operations |
| 2 | Hierarchy | Validate every parent/base identity and complete requested new hierarchy |
| 3 | Business rules | Enforce flag compatibility, unique children and raw expenditure placement |
| 4 | Immutable handoff | Validate the exact native package and return results to Task Hook/Data Loader; no direct write |

## Design Rules

At DESIGN, compare explicitly supplied child parent-name statements with the intended structure and base before preparing an artifact. Reject conflicts without rewriting them; omitted statements are not invented. When an original native artifact is supplied, its separate native-parent inspection remains required.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any request | Blocker | inspect_burden_structure_artifacts | Existing name; update, copy, rename, end-date, delete, child omission/removal or explicit-null change | Keep these operations held pending a separately verified and approved contract | No automatic conversion/upsert |
| Flags after defaulting | Blocker | inspect_burden_structure_artifacts | DefaultOvrSchFlag Y with OverrideSchFlag N; or requested DefaultOvrSchFlag Y and another exported default-Y structure exists | Use compatible flags and avoid a second global default | No silent changes to another structure |
| Child hierarchy | Blocker | resolve_burden_structure_references | Detached child, parent mismatch, duplicate base/code/expenditure key, or assignment type different from the independently matched base's verified native type | Match exact structure/base parents and preserve the actual eligible type; non-Burden Cost types are not rejected solely for their type | No detached parent or type coercion |
| Type-dependent completeness | Blocker | resolve_burden_base_type | Any requested cost code under native OTHER; missing expenditure under any base; or missing code under any non-OTHER base | OTHER is an expenditure-only branch: preserve the request and ask for a compatible choice if codes were supplied. Other verified eligible types require codes and expenditures. Never silently drop children to make preparation pass | No automatic child removal or partial usable setup |
| Expenditure placement | Blocker | resolve_burden_structure_references | Same expenditure type assigned to more than one INDIRECT COST base in this new structure | Place it in one Burden Cost base | No silent reassignment |
| Additive code | Blocker | resolve_burden_structure_type | Effective code precedence differs from 1 | Use the simple supported additive precedence 1; broader values require separate scope review | No overwrite of supplied value |
| Precedence code | Blocker | resolve_burden_structure_type | Missing integer precedence, or caller expects an inferred code order | Supply every order explicitly; equal values are not rejected merely because they are equal | No inferred sequencing |
| Package | Blocker | inspect_burden_structure_artifacts | Metadata/header drift; unsafe/extra members or unknown columns; any existing row included as a mutation; DFF/translation/internal-ID fields | Preserve native metadata/headers and package only complete requested creates | No schema invention |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_burden_structure_artifacts | Scope, flags and package enforcement | Confirmed new name, current default flags, validated native schema | ora_reference_lookups.md |
| resolve_burden_structure_references | Hierarchy and expenditure placement | Exact active references and cardinalities | ora_reference_lookups.md |
| resolve_burden_structure_type | Calculation and precedence rules | Verified meaning/code | ora_reference_lookups.md |
| resolve_burden_base_type | Type-dependent child rules | Independently verified actual native type per selected base | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBS.DESIGN | step | 60 | design_enforcement | passed->PJFBS.HANDOFF;blocked->PJFBS.ERROR | PJFBS.DEFAULTS | stop | Enforce every applicable business rule before immutable preview |
