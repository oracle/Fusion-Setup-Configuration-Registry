# Attachment category dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Current native baseline and template | Acquire through owning task export; verify exact target/task/release |
| 2 | Registered application, eligible module and existing entities | Verify the PJR application registry row and eligible module, then qualify the category code and any requested entity; no prerequisite entity creation |
| 3 | Category before pair | Native categories load before mappings; unrelated Project Resource Management tasks are not prerequisites |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PCAC.MODULE | Eligible module | Yes | Create | Verify | Current target taxonomy | resolve_project_management_module | Native creation requires an eligible module identity | Choose verified Project Resource Management context | ModuleId and module eligibility evidence |
| PCAC.APPLICATION | Registered PJR application | Yes | Create | Verify | Current target application taxonomy row and FND_APPLICATION mapping | verify_native_category_application | New rows require the owning product's ApplicationId | Confirm application ID 10040 for PJR | ApplicationId and application registry evidence |
| PCAC.IDENTITY | Exact category/entity | Yes | All requested keys | Verify | Qualified exact-name reader | verify_category_entity_identity | Separate absence from failed reads; no entity creation | Identify intended existing business-page entity | Category and entity identities; pair existence |
| PCAC.BASELINE | Current definitions/protection/pairs | Yes | Preview or post-state comparison | Verify | Named completed native exports | inspect_native_category_baseline | Preservation and custom-only updates need full evidence | Resolve missing protection before update | Baseline fields, audit evidence and affected pair set |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | All required evidence exact and current | Read-only lookup only |
| Blocked | Absent module/entity, unreadable or ambiguous identity, unknown protection | No implied prerequisite creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCAC.DEPENDENCIES | step | 30 | resolve_dependency | passed->PCAC.DEFAULTS;failed->RETURN_ISSUES | PCAC.LOOKUPS | stop | Every request |
