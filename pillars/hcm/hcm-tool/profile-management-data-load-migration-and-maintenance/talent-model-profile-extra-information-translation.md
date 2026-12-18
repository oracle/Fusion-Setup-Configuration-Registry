---
task_code: "CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION"
task_name: "Talent Model Profile Extra Information Translation"
parent_skill_id: "hcm.hcm-tool.profile-management-data-load-migration-and-maintenance"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Profile Management Data Load, Migration, and Maintenance"
functional_area_code: "CUSTOM_PROFILE_MANAGEMENT_DATA_LOAD_MIGRATION_AND_MAINTENANCE"
execution_mode: "hybrid"
---

# Talent Model Profile Extra Information Translation

Use the parent [live-metadata workflow](SKILL.md) for this catalog task.
Core Data Loader resolves the native object's registered root, sections,
attributes and directives against the selected target. Do not use historical
provider blocks or rename this object into another root family. Preserve the
complete native source and evaluate the matching task in the shared ready
[registry](ora-resource/ora_rule_registry.json) from captured session records.
Use Core's memory-only approval and submission, then the parent's automatic
30-second monitoring window for up to 1800 seconds with the user stop option.

After successful loading, complete the parent's
[automatic search-indexing workflow](references/profile-search-visibility.md)
for the affected parent index. The agent runs any required Core ESS job and
tracks completion; no UI visibility check or user-run job is required.
