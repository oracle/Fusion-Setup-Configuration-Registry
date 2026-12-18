# Attachment category design gates

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and protection | Require permitted custom create/update/add/reuse scope |
| 2 | Identity and preservation | Use qualified readers and full baseline; compare before writing |
| 3 | Immutable source | Resolve current values and compatible column intentions before owner preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create or identify an existing category | Error | verify_category_entity_identity | CategoryName is a unique enterprise key independent of ModuleId. An existing code with different requested state cannot be treated as a new category or silently updated | Report the duplicate and require explicit permitted-update intent; a fully matching request may return verified ALREADY_MATCHES | No |
| Any mutation | Error |  | Delete, CategoryName rename, module/application move, entity creation or existing association-field change | Route additional work to its owner; no silent conversion | No |
| Existing row change | Error | inspect_native_category_baseline | Seeded creator SEED_DATA_FROM_APPLICATION, missing definition or unknown protection | Retain protected row; obtain custom-row evidence | No |
| Creation or UserName update in production | Error |  | Isolated native display-name conflict test not yet accepted | Hold production operation; controlled non-production qualification only | No |
| Explicit Description clear | Error |  | Description clearing is outside this version's accepted scope | Reject before native preparation; future support requires separate reviewed design and isolated target acceptance | No |
| Requested key or pair | Error | verify_category_entity_identity | Unknown identity, failed read or absent entity | Resolve references; failed read is never absence | No |
| Native module selection | Error | resolve_project_management_module | Module not exact eligible target module | Obtain an explicit eligible module value | No |
| Native application selection for creation | Error | verify_native_category_application | Missing, ambiguous or conflicting application registry evidence, create row uses the wrong ApplicationId, or a supplied value disagrees | Serialize the verified PJF ApplicationId 10037 on every create, including when the task export is empty | No |
| Before final source preparation | Error | inspect_native_category_baseline | Requested state changed since proposal, known duplicate display name, or preservation not established | Reconcile/revise proposal; exact match is verified no-op; existing pair is reused | No |
| Business page visibility | Error |  | Requested access outcome lacks intended page/entity/role verification | Association is not a security grant; use owning security workflow | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_native_category_baseline | Existing row change, preservation and compare-first | Current definitions, audit protection, requested fields and pairs | ora_reference_lookups.md |
| verify_category_entity_identity | Every requested key or pair | Exact identities, authoritative category absence and pair state | ora_reference_lookups.md |
| resolve_project_management_module | Native creation | Eligible ModuleId and module eligibility evidence | ora_reference_lookups.md |
| verify_native_category_application | Native creation | Final create row carries integer 10037 verified against the exact PJF application registry row for this target | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCAC.DESIGN | step | 50 | design_enforcement | passed->PCAC.EXECUTION_GATE;failed->RETURN_ISSUES | PCAC.DEFAULTS | stop | Every request |
