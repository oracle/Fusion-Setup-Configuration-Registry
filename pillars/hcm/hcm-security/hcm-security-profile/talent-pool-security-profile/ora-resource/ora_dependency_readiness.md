# Talent Pool Security Profile Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Profile selection or creation | Select a delivered profile or create the required nonprivate-pool profile |
| 2 | Role association | Associate the selected profile with each role that needs nonprivate talent-pool access |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| talent_pool_profile_role_association | Target role has the selected Talent Pool Security Profile | Yes | Verifying effective role access to nonprivate talent pools | Verify | Implementation guide; Assign Security Profiles to Role | | A profile controls access for users only after it is associated with the applicable role | Complete and verify the profile association using Workforce Deployment > Users and Security > Assign Security Profiles to Role | Assigned profile and target role |
| it_security_manager_access | Administrator has IT Security Manager privileges | Yes | Associating a created profile with a specific role | Verify | Implementation guide | | The guide requires IT Security Manager access for role-specific profile assignment | Use a user with ORA_FND_IT_SECURITY_MANAGER_JOB role or equivalent privileges | Authorized administrator identity |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | The documented prerequisite is confirmed | No |
| Verify | A documented prerequisite requires confirmation | No |
| Blocked | A prerequisite is unavailable or unverified | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPPSP.CHECK_READINESS | decision | 1 | resolve_dependency | satisfied->TPPSP.VALIDATE_INPUTS;blocked->RETURN_ISSUES | none | stop | Before validating profile creation, an existing-profile update, or role assignment |
