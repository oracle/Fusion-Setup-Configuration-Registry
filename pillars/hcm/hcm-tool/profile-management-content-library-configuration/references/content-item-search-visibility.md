# Automatic catalog and content-item indexing

After supported Item Catalog or catalog-backed Content Item creation succeeds,
the agent completes indexing as part of the task. Do not wait for the user to
report a hidden item, require a UI visibility check, or ask the user to run ESS
manually. This applies to generated FSM packages and supplied native sources.

Follow the shared [automatic indexing workflow](../../profile-management-data-load-migration-and-maintenance/references/profile-search-visibility.md)
for ingestion selection, Core execution, authorization, deduplication,
monitoring and completion results. This guide selects the content-item scope;
it does not introduce another execution path or relax creation/provider gates.

Use the [single workflow approval policy](../../profile-types-and-content-section-configuration/references/workflow-approval.md):
review creation and its conditional ESS indexing together, obtain one approval,
and automatically carry it into the scoped Core ESS handoff. Do not introduce
another indexing approval question after the approved creation succeeds.

- Index: **`fa-hcm-contentitem`**.
- Prefer a successful applicable HDL post-process or confirmed service-ingestion
  outcome over a new initial job.
- If no applicable completed incremental path exists, the agent submits **ESS
  job to create index definition and perform initial ingest to OSCS** through
  Core ESS with **Index Name to Reingest = `fa-hcm-contentitem`**, then monitors
  completion. FSM import success alone is not an ingestion receipt.
- One indexing operation covers the affected catalog/item scope; do not submit
  separate initial jobs for each child, translation or skill. Never leave the
  index blank or replay an import to make an item searchable.

Oracle lists this index in [Run Initial Data Ingestion](https://docs.oracle.com/en/cloud/saas/human-resources/faeos/run-initial-data-ingestion.html).
Person and Job/model profiles use their own values in the shared workflow.

Return `search_indexing_result` separately from import/readback results. Mark
the overall creation task complete only after applicable ingestion succeeds.
For a timeout, failed job or missing Core capability, retain the creation result,
ESS IDs and diagnostics and report the concrete indexing blocker. Do not
replace agent execution with instructions for the user to run Scheduled Processes.
No visual UI verification is required or implied by this result.
