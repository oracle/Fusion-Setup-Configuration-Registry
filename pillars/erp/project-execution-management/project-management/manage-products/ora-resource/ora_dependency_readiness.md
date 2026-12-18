# Manage Products Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPR.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->MPR.DEFAULTS;pending->MPR.DEFAULTS;invalid->MPR.ISSUES | MPR.REFERENCE_POLICY | stop | Native representation and source prerequisites; reference validity remains deferred |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Business input | Collect explicit code, name and family choice |
| 2 | Native representation | Apply the reference resource's representation boundary and bind the actual task template |
| 3 | Supported handoff | Preserve the selected project and owning workflow gates |

Cross-task sequencing remains with the project workflow. No dependency row
authorizes a reference lookup or implicit prerequisite creation.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| MPR.FAMILY | Native family representation | Yes | Every product | Verify | Explicit native input or mapping established by its documented owning workflow | | Native file needs a code; target validity belongs to Fusion | Evaluate representation only; absent mapping is MPR.MAPPING_REQUIRED | Supplied or established ProductFamilyCode |
| MPR.CURRENT | Safe preservation context | Conditional | Update serialization or later saved-state/no-op comparison | Verify | Established original/current/requested state and explicit affected field and language scope; qualified native parent-binding evidence for a product-name change | | Do not invent before-state, name propagation or parent-reference values | Apply Description Presence Policy for ProductDesc and Product Name Change Policy for main or translated names in ora_defaulting_rules.md. A name change requires unchanged code, separate current/requested names, selected languages and qualified binding; hold only the affected carrier when missing. No initial target lookup | Available preservation context and, for name changes, the qualified name/parent mapping |
| MPR.LANGUAGE | Native translation representations | Conditional | Translation requested | Verify | Explicit native Language and SourceLang or documented owning-workflow mapping | | Representation is distinct from membership or installation | Preserve both codes separately; no initial language query | Language and SourceLang |

Verify is an instruction to evaluate the stated representation/context, not
a target-reference read. Derive Satisfied or Pending from the actual request;
do not treat these static rows as already satisfied. A satisfied representation
does not certify reference existence or eligibility.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required representation and safe source context are supplied | No reference lookup or prerequisite creation |
| Pending | Native mapping or safe preservation context is absent | No; retain input and identify the affected serialization gap |
| Needs input | Required business choice is absent | Collect that choice without inventing identifiers |
| Invalid | Actual input or source-shape constraint fails | Correct the demonstrated issue only |
