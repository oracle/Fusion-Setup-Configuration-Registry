# Configure Public Worker Access Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Profile option | For every create or edit, invoke Manage Administrator Profile Values with ProfileOptionCode = ORA_PER_PUBLIC_WORKER_ACCESS_ENABLED; require a verified effective value of Y or M before continuing |
| 2 | Profile option change | Only when requested by the user, execute through Manage Administrator Profile Values and recheck the effective value before resuming; never automatically enable or update it |
| 3 | Configuration Name availability | Confirm no exact Name match before a create, or exactly one exact unchanged Name match before an update or delete. |
| 4 | Rule Builder and search index | Deploy the DFF and publish its search-index metadata before advanced-filter validation |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PWA-CONFIGURATION-NAME | Configuration Name availability | Yes | A PWA configuration is created, updated, or deleted | Verify | publicWorkerAccess through core.fusion-api.rest-api-client | verify_pwa_configuration_name_availability | A create must not duplicate an existing configuration Name, and an update or delete must identify exactly one existing configuration by its unchanged Name | Supply a unique Name for a create or the exact existing Name for an update or delete. A rename is unsupported by this task. | Configuration Name availability and existing-configuration evidence |
| PWA-PROFILE | Public Worker Access profile option | Yes | A PWA configuration is created or edited | Verify | hcm.hcm-security.hcm-security-common.manage-administrator-profile-values | verify_public_worker_access_profile_option | Only a verified effective value of Y or M permits continuation | Invoke Manage Administrator Profile Values with ProfileOptionCode = ORA_PER_PUBLIC_WORKER_ACCESS_ENABLED. Stop and report the prerequisite for N, missing, ambiguous, unreadable, or unsupported effective values; do not infer from the site value | Effective and site-level values and verification status |
| PWA-PROFILE-CHANGE | Public Worker Access profile-option change | Yes | The user requests changing ORA_PER_PUBLIC_WORKER_ACCESS_ENABLED | Route | hcm.hcm-security.hcm-security-common.manage-administrator-profile-values | | This task must not automatically enable or update the profile option | Execute the requested change through Manage Administrator Profile Values under its workflow, then recheck the effective value and resume only for verified Y or M | Requested change, execution outcome, and fresh effective-value verification |
| PWA-MODE | Enterprise or Role Based prerequisite | Yes | The effective profile value is verified as Y or M | Verify | ora_design_enforcement.md | | Profile verification does not replace the design prerequisites | Require Y for Enterprise or M for Role Based, then continue with the matching prerequisite and remaining validations. Stop and report the prerequisite when the effective value does not match the requested design | Design prerequisite results |
| PWA-DFF-INDEX | Search-index attribute publication | Yes | An advanced filter uses a DFF attribute | Verify | Manage Search Indexes result and completed ESS request | verify_dff_search_index_publication | Rule Builder rejects invalid or unpublished DFF attributes | Publish the selected DFF attribute before package creation or update | Published attribute and request ID |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | A create has zero exact configuration-Name matches, or an update or delete has exactly one exact unchanged Name match | Yes; read-only lookup only |
| Blocked | A create duplicates an existing configuration Name, an update or delete has zero or multiple exact matches, or a rename is requested | No; provide a unique Name, the exact existing Name, or use a separately supported rename route |
| Verify | A documented prerequisite must be confirmed | No |
| Blocked | A required prerequisite is missing | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PWA.CHECK_DEPENDENCIES | decision | 3 | resolve_dependency | satisfied->PWA.RESOLVE_REFERENCES;blocked->PWA.BLOCKED | PWA.VERIFY_CONFIGURATION_NAME | stop | Configuration Name availability and input validation passed for a Data Loader package |
