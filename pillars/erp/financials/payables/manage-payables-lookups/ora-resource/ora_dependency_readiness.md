# Payables lookup REST dependencies

Scope: AP_MANAGE_PAYABLES_LOOKUPS, Financials / Payables.
Unsupported code-update requests stop at intake before these dependencies run.
Lookup mechanics belong to ora_reference_lookups.md; core owns REST transport.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| RES-IDENTITY | Unique lookup identity | Yes | Existing-type reads, code create and type updates | Verify | Explicit view selection or complete current discovery response | resolve_payables_lookup_identity | Avoids guessing a technical view ID | Supply exact type; discovery resolves a unique view and asks only for ambiguous identities | Exact LookupType and ViewApplicationId; separate owning application context |
| RES-PARENT | Existing selected parent | Yes | Existing-type reads, code create and type updates | Verify | Sufficient current task-export evidence for view-200 code creation, otherwise current Fusion lookup response | resolve_payables_lookup_parent_context | Establishes the parent without a redundant REST lookup when export evidence is sufficient | Follow the reference resolver's export-first selection and conditional REST resolution; export omission alone does not block code-only preparation | Resolved exact parent context and evidence reference |
| RES-TYPE-ABSENCE | Available exact new type/view pair | Yes | Generic type create | Verify | Current complete exact Fusion query | resolve_payables_lookup_type_absence | Keeps creation separate from existing-parent resolution | Resolve collisions or visibility failures before preview | ABSENT receipt and current provenance |
| RES-TYPE-MODULE | Current Payables application module | Yes | Generic type create | Verify | Current Fusion taxonomy evidence | resolve_payables_lookup_module | Establishes Payables module identity independently of view ID | Resolve the exact AP application module | Bound moduleEvidence |
| RES-CODE | Selected code resource | Conditional | Read code or create collision check outside view 200 | Verify only when applicable | Current Fusion response under the exact selected parent | resolve_payables_lookup_resource | Establishes read identity or a supported creation collision check | Follow returned links and complete collection paging; do not require an absence check for view-200 creation | Bound read item address or collision evidence |
| RES-CONFIGURATION | Known configuration | Yes | Code create or configuration-sensitive type update | Verify | Exact resolved parent | resolve_payables_lookup_parent_context | Supplies the policy input owned by design enforcement | Reuse resolved context; resolve unknown context and block conflicting evidence under the reference rules | Exact U, E or S |
| RES-CODE-CREATOR | Exact code creator | Conditional | Explicit creator inquiry | Verify only when selected | Current code-level Fusion audit response | resolve_payables_lookup_code_creator | Distinguishes the exact seed-data marker without using parent or translation audit fields | Report unknown when the requested audit evidence is unresolved | Exact CreatedBy and audit evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Missing input | Required selector is absent | Request the exact input |
| Unresolved reference | Missing, ambiguous, inaccessible or stale current context | Continue only the selected read resolution; hold writes |
| Satisfied | Applicable references are established | Continue to defaults and design rules |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->APLKP.DEFAULTS;unresolved->APLKP.ERROR | APLKP.LOOKUPS | stop | Evaluate references required by the selected operation; reuse sufficient exported parent context for view-200 FSM code creation without repeating parent REST resolution |
