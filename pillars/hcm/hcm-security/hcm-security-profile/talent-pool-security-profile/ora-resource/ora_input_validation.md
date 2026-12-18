# Talent Pool Security Profile Input Validation

## Validation Stages

| Stage | What Happens |
|---|---|
| TPPSP.VALIDATE_INPUTS | Evaluate only Required Groups and Field Validation rows whose Applies When names TPPSP.VALIDATE_INPUTS. Check supplied identity, explicit enable choice and selected scope values. Unset resolved IDs and CSV defaults are permitted at this stage; do not run the prepared-CSV checks. |
| TPPSP.VALIDATE_PREPARED_CSV | After reference resolution and CSV defaulting, evaluate only Required Groups and Field Validation rows whose Applies When names TPPSP.VALIDATE_PREPARED_CSV. Require the completed parent and every selected child relationship; stop on missing, unresolved or conflicting values before design readiness, preview or upload. |
| Delivered-profile selection | Use the existing valid_delivered_profile branch. Both CSV preparation and TPPSP.VALIDATE_PREPARED_CSV are inapplicable. |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Update request | Explicit update operation, exact existing profile name, and requested field or scope delta | Stop | Request the missing target or change; never reinterpret an update as creation | During TPPSP.VALIDATE_INPUTS; Updating an existing profile | |
| Profile identity | Nonblank profile name; uniqueness is resolved at TPPSP.RESOLVE_SCOPE_VALUES | Stop | Provide a Talent Pool Security Profile name; do not require a completed uniqueness lookup at initial validation | During TPPSP.VALIDATE_INPUTS; Creating a profile |  |
| Access criteria | At least one selected scope dimension: Business Unit, Department, or Job Family | Stop | Request an explicit scope selection; do not infer a dimension or continue with all three SecureBy flags unselected | During TPPSP.VALIDATE_INPUTS; Creating a new profile; not selecting a delivered profile |  |
| Business Unit values | One or more Business Unit values | Stop | Provide at least one Business Unit value | During TPPSP.VALIDATE_INPUTS; Business Unit scope is selected | resolve_business_unit |
| Business Unit CSV relationship | One parent profile row and one child Business Unit row linked by the profile name and grouping key | Stop | Build the parent and child rows using the documented ViewInstanceName and GroupingKey values | During TPPSP.VALIDATE_PREPARED_CSV; SecureByBusinessUnit is Y for FSM CSV import | resolve_business_unit |
| Department values | One or more Department values | Stop | Provide at least one Department value | During TPPSP.VALIDATE_INPUTS; Department scope is selected | resolve_department |
| Department CSV relationship | One parent profile row and one child Department row linked by the profile name and supported template relationship fields | Stop | Build the parent and child rows from the supported FSM CSV template after resolving the Department | During TPPSP.VALIDATE_PREPARED_CSV; SecureByDepartment is Y for FSM CSV import | resolve_department |
| Job Family values | One or more Job Family values | Stop | Provide at least one Job Family value | During TPPSP.VALIDATE_INPUTS; Job Family scope is selected | resolve_job_family |
| Job Family CSV relationship | One parent profile row and one child Job Family row linked by the profile name and supported template relationship fields | Stop | Build the parent and child rows from the supported FSM CSV template after resolving the Job Family | During TPPSP.VALIDATE_PREPARED_CSV; SecureByJobFamily is Y for FSM CSV import | resolve_job_family |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A predefined profile is selected | Valid | Record the selected delivered profile; do not create a duplicate profile | |
| A new profile is requested | Valid | Validate supplied name, explicit enabled state and selected scope values only; resolve uniqueness and IDs in the next node | |
| Role-specific access is requested | Verify | Confirm the profile is associated with the target role through Assign Security Profiles to Role | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Profile name | Require a nonblank name; defer uniqueness to TPPSP.RESOLVE_SCOPE_VALUES | During TPPSP.VALIDATE_INPUTS; Creating a profile |  |
| Enable state | Require an explicit Enabled or Disabled choice for creation. For updates, accept Enabled/true/Y or Disabled/false/N (case-insensitive); normalize to one boolean and reject other values or contradictory choices. Preserve the current EnabledFlag when omitted; never infer activation from a scope addition | During TPPSP.VALIDATE_INPUTS; Creating or updating a profile |  |
| Update delta shape | Require at least one explicit requested field or scope change. Addition lists must be nonempty; an explicit SecureBy flag enable must include additions for that dimension. Reject an empty delta, unknown field names, and conflicting values. Recognized removal/replacement, rename, SecureBy disable and other parent-change requests continue to the update design gate for an explicit unsupported-operation refusal; creation-scope fields are not required for an enable-only update | During TPPSP.VALIDATE_INPUTS; Updating an existing profile |  |
| Scope dimension | Accept only Business Unit, Department, or Job Family as the documented nonprivate-pool scope dimensions | During TPPSP.VALIDATE_INPUTS; A scope dimension is selected |  |
| Business Unit value | Require an explicit Business Unit selection; do not guess a value | During TPPSP.VALIDATE_INPUTS; Business Unit scope is selected |  |
| Parent profile CSV row | Require ViewInstanceName TalentPoolSecurityProfileVO and GroupingKey equal to the profile Name | During TPPSP.VALIDATE_PREPARED_CSV; Creating a new profile through FSM CSV import |  |
| Business Unit child CSV row | Require BusinessUnitId from resolve_business_unit, qualified parent reference ORA_TALENT_POOLS_SECURITY_PROFILE.Name and child Name both equal to the profile Name, BusinessUnitName equal to the selected Business Unit name, ViewInstanceName PoolSecProfBusinessUnit, and GroupingKey equal to Profile Name,Business Unit Name | During TPPSP.VALIDATE_PREPARED_CSV; SecureByBusinessUnit is Y for FSM CSV import | resolve_business_unit |
| Blank BusinessUnitId | Stop before preview or upload; BusinessUnitName alone is not accepted for the imported child row | During TPPSP.VALIDATE_PREPARED_CSV; SecureByBusinessUnit is Y for FSM CSV import | resolve_business_unit |
| Unselected Business Unit security | Do not emit an ORA_TALENT_POOLS_SECURITY_PROFILE_BUSINESS_UNIT child row or BusinessUnitId | During TPPSP.VALIDATE_PREPARED_CSV; SecureByBusinessUnit is N for FSM CSV import |  |
| Department value | Require an explicit Department selection; do not guess a value | During TPPSP.VALIDATE_INPUTS; Department scope is selected |  |
| Department child CSV row | Require DepartmentId from resolve_department, qualified parent reference ORA_TALENT_POOLS_SECURITY_PROFILE.Name and child Name both equal to the profile Name, DepartmentName equal to the selected Department name, ViewInstanceName PoolSecProfDepartment, and GroupingKey equal to Profile Name,Department Name | During TPPSP.VALIDATE_PREPARED_CSV; SecureByDepartment is Y for FSM CSV import | resolve_department |
| Blank DepartmentId | Stop before preview or upload; DepartmentName alone is not accepted for the imported child row | During TPPSP.VALIDATE_PREPARED_CSV; SecureByDepartment is Y for FSM CSV import | resolve_department |
| Unselected Department security | Do not emit an ORA_TALENT_POOLS_SECURITY_PROFILE_DEPARTMENT child row or DepartmentId | During TPPSP.VALIDATE_PREPARED_CSV; SecureByDepartment is N for FSM CSV import |  |
| Job Family value | Require an explicit Job Family selection; do not guess a value | During TPPSP.VALIDATE_INPUTS; Job Family scope is selected |  |
| Job Family child CSV row | Require JobFamilyId from resolve_job_family, qualified parent reference ORA_TALENT_POOLS_SECURITY_PROFILE.Name and child Name both equal to the profile Name, JobFamilyName equal to the selected Job Family name, ViewInstanceName PoolSecProfJobFamily, and GroupingKey equal to Profile Name,Job Family Name | During TPPSP.VALIDATE_PREPARED_CSV; SecureByJobFamily is Y for FSM CSV import | resolve_job_family |
| Blank JobFamilyId | Stop before preview or upload; JobFamilyName alone is not accepted for the imported child row | During TPPSP.VALIDATE_PREPARED_CSV; SecureByJobFamily is Y for FSM CSV import | resolve_job_family |
| Unselected Job Family security | Do not emit an ORA_TALENT_POOLS_SECURITY_PROFILE_JOB_FAMILY child row or JobFamilyId | During TPPSP.VALIDATE_PREPARED_CSV; SecureByJobFamily is N for FSM CSV import |  |

Source: [Oracle — Create a Security Profile for Talent Pools](https://docs.oracle.com/en/cloud/saas/human-resources/ochus/create-a-security-profile-for-talent-pools.html), creation step 4 and steps 5–7.

Evidence: [Captured templates, completed export, and golden scenarios](../tests/golden-scenarios.md).
The 2026-10-13 completed export verifies relationship values for the parent and
all three children on Fusion release 11.13.26.10.0. Its child foreign keys are
blank; this demonstrates export serialization only. For prepared create-imports,
retain the conservative requirement to resolve IDs until authoritative import
evidence establishes an alternative. Do not describe blank-ID imports as proven
accepted or rejected by this export.

## Branch Outcomes

| Situation | What Happens |
|---|---|
| Valid update request | Return valid_update_profile only for an explicit existing-profile update with a nonblank exact profile name and an explicit update delta passing Update delta shape and Enable state; operation support is decided at the update design gate; target IDs and current relationships are resolved next, not required as initial input |
| Valid new-profile input | Return valid_new_profile; continue to name/scope resolution and creation defaults |
| Valid delivered-profile selection | Return valid_delivered_profile; preserve the profile and proceed directly to delivered-profile design checks; creation-scope requirements, name-uniqueness lookup and CSV defaults do not apply |
| Invalid initial input or selection | Return invalid; stop with the missing or invalid supplied input; an unset lookup/default output is not an initial-input failure |
| Completed CSV passes its contract | Return prepared_valid; continue to the new-profile design gate |
| Completed CSV still has a missing, unresolved or conflicting contract value | Return prepared_invalid; stop before design readiness, preview or upload |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPPSP.VALIDATE_INPUTS | decision | 10 | validate_input | valid_update_profile->TPPSP.RESOLVE_UPDATE_TARGET;valid_new_profile->TPPSP.RESOLVE_SCOPE_VALUES;valid_delivered_profile->TPPSP.ENFORCE_DELIVERED_DESIGN;invalid->RETURN_ISSUES | TPPSP.CHECK_READINESS | stop | A new profile is requested, an existing profile update is requested, or a predefined profile is selected for role assignment; evaluate only TPPSP.VALIDATE_INPUTS rows |
| TPPSP.VALIDATE_PREPARED_CSV | decision | 27 | validate_input | prepared_valid->TPPSP.ENFORCE_DESIGN;prepared_invalid->RETURN_ISSUES | TPPSP.APPLY_CSV_RELATIONSHIP_DEFAULTS | stop | A new profile is prepared through FSM CSV import after lookups and defaults; evaluate only TPPSP.VALIDATE_PREPARED_CSV rows |
