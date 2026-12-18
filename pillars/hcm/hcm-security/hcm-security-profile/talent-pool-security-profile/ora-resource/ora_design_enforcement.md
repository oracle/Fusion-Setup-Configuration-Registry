# Talent Pool Security Profile Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Select the access model | Use a predefined profile when it meets the role's required access, or create a profile only for nonprivate-pool access |
| 2 | Define nonprivate scope | Limit a created profile using the required business units, departments, or job families |
| 3 | Activate intentionally | Select Enabled only when the new profile should be active |
| 4 | Associate with roles | Assign the selected or created profile to the relevant roles through Assign Security Profiles to Role |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Selecting a delivered profile | Error | | The selected profile does not match the intended access population | Use View All Talent Pools for all private and nonprivate pools, View All Public Talent Pools for all nonprivate pools, or View By Ownership for pools owned by the user | Yes |
| Creating a profile | Error | resolve_existing_talent_pool_security_profile | The requested profile name is not confirmed unique | Choose a unique profile name before submission | Yes |
| Business Unit scope is selected | Error | resolve_business_unit | A selected Business Unit value is unresolved | Resolve each selected Business Unit before submission | Yes |
| Department scope is selected | Error | resolve_department | A selected Department value is unresolved | Resolve each selected Department before submission | Yes |
| Job Family scope is selected | Error | resolve_job_family | A selected Job Family value is unresolved | Resolve each selected Job Family before submission | Yes |
| Configuring access criteria | Error | | An access dimension outside Business Unit, Department, or Job Family is requested | Use only the documented nonprivate-pool access dimensions | No |
| Reporting role access as effective | Error | | The profile is not associated with the target role | Associate the selected profile with the role through Assign Security Profiles to Role | Yes |
| Attempting to set Talent Pool Access check boxes | Error | | A configuration requires selecting the disabled Talent Pool Access check boxes | Do not attempt to override the disabled check boxes; use the documented scope selections | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_existing_talent_pool_security_profile | A new profile name is supplied | Existing-profile status | ora_reference_lookups.md |
| resolve_business_unit | Business Unit scope is selected | BusinessUnitId and Name | ora_reference_lookups.md |
| resolve_department | Department scope is selected | OrganizationId and Name | ora_reference_lookups.md |
| resolve_job_family | Job Family scope is selected | JobFamilyId and JobFamilyName | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPPSP.ENFORCE_DESIGN | decision | 30 | design_enforcement | compliant->TPPSP.READY;blocked->RETURN_ISSUES | TPPSP.VALIDATE_PREPARED_CSV | stop | A new profile is requested, after reference resolution, FSM CSV defaulting and completed-CSV validation |
| TPPSP.ENFORCE_DELIVERED_DESIGN | decision | 35 | design_enforcement | compliant->TPPSP.READY_DELIVERED;blocked->RETURN_ISSUES | TPPSP.VALIDATE_INPUTS | stop | A delivered profile is selected; apply delivered access-model checks and role-association checks only when reporting effective role access |
| TPPSP.ENFORCE_UPDATE_DESIGN | decision | 36 | design_enforcement | compliant->TPPSP.READY_UPDATE;blocked->RETURN_ISSUES | TPPSP.RESOLVE_UPDATE_TARGET | stop | An existing-profile update is requested; evaluate Existing Profile Update Gates before returning preparation readiness |

## Existing Profile Update Gates

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Updating an existing profile | Error | resolve_update_profile | Exact target identity is unresolved, missing or ambiguous | Resolve one existing parent; never apply creation uniqueness rules or blank its current identity | Yes |
| Adding a scope relationship | Error | resolve_update_relationships | Complete current state is unavailable or the proposed load changes unrelated settings or removes unrelated relationships | Preserve all current flags and relationships; union the requested addition with the current scope; an already present addition is a no-op | Yes |
| Update operation support | Error | | A requested delta includes relationship removal, replacement, clearing, renaming, disabling a SecureBy flag, or parent-field changes other than EnabledFlag and explicitly enabling a SecureBy flag with additions | Return blocked for the whole request; support only enable/disable and additive Business Unit, Department and Job Family changes. Do not partially prepare an unsupported mixed request or infer deletion from omitted rows | No |
| Updating enable state | Error | resolve_update_profile | Proposed EnabledFlag differs from the normalized explicit choice or changes when the choice was omitted | Apply the explicit boolean choice exactly; otherwise preserve the baseline EnabledFlag. If already equal, record a no-op | Yes |
| Adding a Business Unit | Error | resolve_business_unit | Added BusinessUnitId is unresolved, the selection is ambiguous, or SecureByBusinessUnit is not enabled and enabling it was not requested | Resolve the exact Business Unit; require explicit consent to enable SecureByBusinessUnit. Union additions by BusinessUnitId; an existing identity is a no-op | Yes |
| Adding a department | Error | resolve_department | Added DepartmentId is unresolved, the selection is ambiguous, or SecureByDepartment is not enabled and enabling it was not requested | Resolve the exact department; require explicit consent to enable SecureByDepartment. Union additions by DepartmentId; an existing identity is a no-op | Yes |
| Adding a Job Family | Error | resolve_job_family | Added JobFamilyId is unresolved, the selection is ambiguous, or SecureByJobFamily is not enabled and enabling it was not requested | Resolve the exact Job Family; require explicit consent to enable SecureByJobFamily. Union additions by JobFamilyId; an existing identity is a no-op | Yes |
| Preparing the update delta | Error | resolve_update_relationships | The proposed parent or child rows differ from the live baseline beyond the explicitly requested supported delta, or an existing parent/child surrogate ID changes | Compare all parent fields and all three relationship collections against the baseline. Preserve every unrelated flag, scope value and existing surrogate ID. Reuse the supported template relationship contract for new rows; do not use creation blank-ID defaults on existing rows | Yes |
| Update is entirely a no-op | Error | resolve_update_relationships | A load is proposed although every requested state and resolved scope identity is already present | Record no change and return preparation readiness with no archive submission; a no-op is not a new successful load | Yes |
| Preparing an FSM update | Error | | No supported current FSM source/template or authoritative update-key and child relationship contract is available | Confirm the import identity and relationship contract before preview; export evidence alone is not proof of update acceptance; never blank existing surrogate keys as a creation default | Yes |
| Updating a delivered profile | Error | | The selected target is a delivered profile and permission to modify that delivered definition is unverified | Stop before load preparation; delivered selection is not authority to mutate its definition | Yes |

Source: [Oracle 26D Export and Import HCM Security Setup](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facsa/export-and-import-hcm-security-setup.html)
identifies the profile and its three child business objects. This establishes
migration scope, not successful acceptance of a particular update payload.
