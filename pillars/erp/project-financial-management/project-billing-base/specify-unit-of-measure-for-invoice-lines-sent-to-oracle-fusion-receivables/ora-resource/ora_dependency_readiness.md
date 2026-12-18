# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Profile schema, definition and levels | Establish both fixed profiles in the selected environment |
| 2 | Configured Site state | Resolve both baselines; distinguish absence from unavailable reads |
| 3 | Requested change classification | Determine view, exact no-op, create or update without substitution |
| 4 | UOM reference | Resolve each changed code through the common eligible choice set |
| 5 | Complete preview | All requested profiles pass before any mutation handoff |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJBUOM.SCHEMA | Supported reader mapping | Yes | Every request | Lookup | Core service metadata | resolve_invoice_uom_profile_schema | Prevent guessed fields or child paths | Resolve the reported provider gap | Schema and method capabilities |
| PJBUOM.DEFINITIONS | Both fixed definitions | Yes | Every request | Lookup | Profile Options provider | resolve_invoice_uom_profile_definitions | Exact identity and preservation | Resolve missing or inconsistent definitions | Business baselines and activation facts |
| PJBUOM.LEVELS | Both level baselines | Yes | Every request; writable Site flags for changes only | Verify | Profile Options provider | resolve_invoice_uom_profile_levels | Site capability does not establish privilege | Resolve capability restrictions before changes | Site flags and preservation baseline |
| PJBUOM.SITE | Both configured Site states | Yes | Every request | Verify | Profile Options provider | resolve_invoice_uom_site_state | Distinguish confirmed absence from failed reads and existing null values | Preserve unrequested absence; requested absence selects create with an explicit eligible code | Presence and exact stored values |
| PJBUOM.CHOICES | Eligible UOM code | Conditional | Each changed supplied code | Lookup | Core REST reader | resolve_invoice_uom_choices | Store an existing eligible code | Correct proven ineligible code or resolve reference availability | Exact code and profile-specific display label |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Complete current evidence supports the selected operation | Read through declared workflow; return selected create/update/no-op preview only |
| Verification unavailable | Read/schema/qualification incomplete or contradictory | Stop mutation; resolve owning reader |
| Missing configured row | Successful complete read proves requested Site row absent | Select create preview; provider approval and execution remain separate |
| Proven ineligible | Qualified complete UOM read proves changed code ineligible | Correct supplied code; no UOM creation |

The UOM class is returned reference context, not an additional consultant input,
filter or setup operation. Invoice generation/transfer and downstream transaction
checks are optional later business validation, not prerequisites for saving Site
configuration. Mutation approval and submission remain in the manifest's Core
handoff, outside this validation graph.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBUOM.CHECK_DEPENDENCIES | step | 7 | resolve_dependency | ready->PJBUOM.APPLY_DEFAULTS;blocked->PJBUOM.HANDLE_ERROR | PJBUOM.READ_UOM_CHOICES | stop | Consume lookup evidence for both profiles; distinguish view/no-op from changed-value readiness |
