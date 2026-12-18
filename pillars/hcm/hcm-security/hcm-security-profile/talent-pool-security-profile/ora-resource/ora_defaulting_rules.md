# Talent Pool Security Profile CSV Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ORA_TALENT_POOLS_SECURITY_PROFILE.ViewInstanceName | TalentPoolSecurityProfileVO | Creating a new profile through FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE.GroupingKey | Profile Name | Creating a new profile through FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE.PoolSecurityProfileId | Blank | Creating a new profile through FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_BUSINESS_UNIT.ORA_TALENT_POOLS_SECURITY_PROFILE.Name | Profile Name | SecureByBusinessUnit is Y for FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_BUSINESS_UNIT.Name | Profile Name | SecureByBusinessUnit is Y for FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_BUSINESS_UNIT.BusinessUnitName | Resolved Business Unit Name | SecureByBusinessUnit is Y for FSM CSV import | No | resolve_business_unit |
| ORA_TALENT_POOLS_SECURITY_PROFILE_BUSINESS_UNIT.BusinessUnitId | Resolved BusinessUnitId | SecureByBusinessUnit is Y for FSM CSV import | No | resolve_business_unit |
| ORA_TALENT_POOLS_SECURITY_PROFILE_BUSINESS_UNIT.ViewInstanceName | PoolSecProfBusinessUnit | SecureByBusinessUnit is Y for FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_BUSINESS_UNIT.GroupingKey | Profile Name,Business Unit Name | SecureByBusinessUnit is Y for FSM CSV import | No | resolve_business_unit |
| ORA_TALENT_POOLS_SECURITY_PROFILE_BUSINESS_UNIT.PoolSecProfBusUnitId | Blank | Creating a new profile through FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_DEPARTMENT.ORA_TALENT_POOLS_SECURITY_PROFILE.Name | Profile Name | SecureByDepartment is Y for FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_DEPARTMENT.Name | Profile Name | SecureByDepartment is Y for FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_DEPARTMENT.DepartmentName | Resolved Department Name | SecureByDepartment is Y for FSM CSV import | No | resolve_department |
| ORA_TALENT_POOLS_SECURITY_PROFILE_DEPARTMENT.DepartmentId | Resolved OrganizationId | SecureByDepartment is Y for FSM CSV import | No | resolve_department |
| ORA_TALENT_POOLS_SECURITY_PROFILE_DEPARTMENT.ViewInstanceName | PoolSecProfDepartment | SecureByDepartment is Y for FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_DEPARTMENT.GroupingKey | Profile Name,Department Name | SecureByDepartment is Y for FSM CSV import | No | resolve_department |
| ORA_TALENT_POOLS_SECURITY_PROFILE_JOB_FAMILY.ORA_TALENT_POOLS_SECURITY_PROFILE.Name | Profile Name | SecureByJobFamily is Y for FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_JOB_FAMILY.Name | Profile Name | SecureByJobFamily is Y for FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_JOB_FAMILY.JobFamilyName | Resolved JobFamilyName | SecureByJobFamily is Y for FSM CSV import | No | resolve_job_family |
| ORA_TALENT_POOLS_SECURITY_PROFILE_JOB_FAMILY.JobFamilyId | Resolved JobFamilyId | SecureByJobFamily is Y for FSM CSV import | No | resolve_job_family |
| ORA_TALENT_POOLS_SECURITY_PROFILE_JOB_FAMILY.ViewInstanceName | PoolSecProfJobFamily | SecureByJobFamily is Y for FSM CSV import | No | |
| ORA_TALENT_POOLS_SECURITY_PROFILE_JOB_FAMILY.GroupingKey | Profile Name,Job Family Name | SecureByJobFamily is Y for FSM CSV import | No | resolve_job_family |

## Default Application Gates

| Situation | What Happens |
|---|---|
| A documented CSV default or resolved-ID field is unset | Fill it only after the required resolver has succeeded and only for a selected scope. Do not invent an ID or scope value. |
| A supplied value matches its documented default or resolved lookup output | Preserve it. |
| A supplied nonblank value conflicts with its documented default or resolved lookup output | Return defaults_blocked; disclose the conflicting field and request correction. Do not silently replace the supplied value. |
| A selected scope has no child row | Do not synthesize an undocumented child row; completed-CSV validation blocks the missing relationship. |
| A scope is unselected | Do not run its lookup or add a child row; preserve any supplied conflicting child for completed-CSV validation to reject. |

## Relationship Evidence and Limits

The completed FSM data export supplied on 2026-10-13 records Fusion release
11.13.26.10.0. Its sanitized evidence is retained in
[the export relationship contract](../tests/fixtures/fsm-export-relationship-contract.json).
It verifies the parent and all three child ViewInstanceName values, the grouping
key patterns, and the qualified parent reference. Apply these defaults only to
new FSM CSV preparation. Do not copy source profile/scope names, IDs, surrogate
keys, or other runtime values. An export is not evidence of create-import
acceptance; retain reference resolution and preview/approval gates.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPPSP.APPLY_CSV_RELATIONSHIP_DEFAULTS | decision | 25 | apply_default | defaults_applied->TPPSP.VALIDATE_PREPARED_CSV;defaults_blocked->RETURN_ISSUES | TPPSP.RESOLVE_SCOPE_VALUES | stop | Creating a new Talent Pool Security Profile through FSM CSV import; emit each scope child defaults only when its corresponding SecureBy flag is Y |
