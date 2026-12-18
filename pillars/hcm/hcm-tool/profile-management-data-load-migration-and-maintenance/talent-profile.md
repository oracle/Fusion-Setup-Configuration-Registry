---
task_code: "CUSTOM_TALENT_PROFILE"
task_name: "Talent Profile"
parent_skill_id: "hcm.hcm-tool.profile-management-data-load-migration-and-maintenance"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Profile Management Data Load, Migration, and Maintenance"
functional_area_code: "CUSTOM_PROFILE_MANAGEMENT_DATA_LOAD_MIGRATION_AND_MAINTENANCE"
execution_mode: "hybrid"
---

# Talent Profile

Use the parent [skill](SKILL.md) for complete native profile sources, including
Enhanced Talent Profile workbooks. Section names are resolved by Core Data
Loader against the selected environment's live registered object and template.
There is no pillar section whitelist. Keep every supplied section and row.

This exact task code/name and filename are discoverable by the existing Core
task-context resolver. Regenerate local planning artifacts for older projects
whose task context has a null `skill_path`; do not hand-edit an active binding
or create a replacement Run Book solely to refresh local guidance.

The ready [rule registry](ora-resource/ora_rule_registry.json) evaluates the
session's captured rows after Core schema validation. Use its declared local
rules, then Core's normal preview and approval on the same live connection.
Missing bespoke rules for a new registered section do not disable this generic
route. A failed live schema or a failed applicable rule still blocks submission.

After accepted submission, use the parent's [automatic status continuation](../profile-types-and-content-section-configuration/references/status-continuation.md):
check immediately, then every 30 seconds for up to 1800 seconds, announce the
stop option, and stop on terminal outcome, error, deadline or user stop. Report
successful processing separately from saved-field verification.

After successful loading, complete [automatic indexing](references/profile-search-visibility.md).
Job/model profiles use `fa-hcm-modelprofile`; person profiles use
`fa-hcm-personprofile`. Reuse successful applicable incremental ingestion or have
the agent submit and monitor the required Core ESS job. No UI visibility check
or user-run job is required. Return `search_indexing_result` before reporting
the indexed creation task complete.
